using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using BepInEx;
using ChaCustom;
using KKAPI.Maker;
using KKBP.Exporter.Core;
using KKBP.Exporter.Core.AdapterKit;
using UnityEngine;

namespace KKBP.Exporter
{
    /// <summary>
    /// Runs one export from a request file, then quits the game (ADR 0012). The request is
    /// BepInEx/config/kkbp-autoexport.json:
    /// <code>
    /// { "card": "/path/card.png", "outfit": 0, "output": "/path/folder",
    ///   "options": { "all_outfits": false, ... }, "dump_shaders": "/path/shaders.json",
    ///   "dump_bundles": [ "/path/kk/abdata/chara/mm_base.unity3d" ],
    ///   "probe_corrections": "/path/out.json", "probe_poses": "/path/poses.json",
    ///   "probe_symmetry": "/path/skinning.json",
    ///   "face": { "blink": false, "eyes_ptn": 0, "eyes_open": 0.0, "eyebrow_open": 0.0 } }
    /// </code>
    /// "face" sets the maker's face after the card loads, for testing Freeze Shape Keys, which keeps it
    /// (ADR 0064); without that option the export makes the face neutral, so "face" changes nothing.
    /// A card's own saved face isn't loaded (Cards.Load).
    /// "probe_corrections" records the game's joint corrections for the poses in "probe_poses"
    /// instead of exporting (CorrectionProbe). "probe_symmetry" also writes how the Body Pass was
    /// skinned (SymmetryProbe).
    /// "dump_bundles" (KKS only) names asset bundles, such as KK's, whose shaders the dump also lists.
    /// Every field but "card" and "output" is optional. The result goes to kkbp-autoexport.result.json
    /// next to the request: { "state": "succeeded" | "failed", "bundle": …, "error": …, "warnings": […] }.
    /// With "folder" instead of "card", it runs the window's batch export on every card in that folder;
    /// the result then has "cards", "bundles" and "failures", and succeeds only if every card exported.
    /// For testing face types (headmods), "list_heads": "/path/heads.json" writes the face types the game
    /// lists instead of exporting, and "heads": "all" or [keys] exports the card once with each face type,
    /// picked as the maker's face type list does, into "output"/head &lt;key&gt;; the result then has "heads",
    /// and succeeds only if every face type exported. A face type's key (<see cref="FaceTypeKey"/>) stays
    /// the same from one launch to the next; its id doesn't, as the Sideloader numbers mods' items as it
    /// loads them.
    /// </summary>
    internal sealed class AutoExport
    {
        private static readonly string RequestPath = Path.Combine(Paths.ConfigPath, "kkbp-autoexport.json");
        private static readonly string ResultPath = Path.Combine(Paths.ConfigPath, "kkbp-autoexport.result.json");

        private readonly Plugin plugin;
        private JsonObject request;
        private readonly JsonObject result = new JsonObject();

        public AutoExport(Plugin plugin)
        {
            this.plugin = plugin;
        }

        public static bool Requested
        {
            get { return File.Exists(RequestPath); }
        }

        public IEnumerator Run()
        {
            Plugin.Log.LogInfo("Auto-export requested by " + RequestPath);
            try
            {
                request = (JsonObject)JsonReader.Parse(File.ReadAllText(RequestPath));
                File.Delete(RequestPath);
            }
            catch (Exception e)
            {
                Finish("The request couldn't be read: " + e.Message);
                yield break;
            }

            // Into the female character maker from the title screen.
            while (!MakerAPI.InsideMaker)
            {
                var title = UnityEngine.Object.FindObjectOfType<TitleScene>();
                if (title != null)
                {
                    yield return new WaitForSecondsRealtime(2f);
                    Step("Opening the maker");
                    title.OnCustomFemale();
                    break;
                }
                yield return new WaitForSecondsRealtime(0.5f);
            }
            while (!MakerAPI.InsideAndLoaded)
            {
                yield return new WaitForSecondsRealtime(0.5f);
            }
            yield return new WaitForSecondsRealtime(2f);

            object cards;
            if (request.TryGet("folder", out cards) && cards != null)
            {
                Step("Exporting every card in " + cards);
                CardBatch batch = null;
                yield return plugin.StartCoroutine(plugin.ExportFolder((string)cards, Options(), (string)request["output"], b => batch = b));
                Finish(batch != null ? batch.Report(result) : plugin.Status);
                yield break;
            }

            Step("Loading the card");

            string error = null;
            try
            {
                Cards.Load((string)request["card"]);
            }
            catch (Exception e)
            {
                error = "The card couldn't be loaded: " + e.Message;
            }
            if (error != null)
            {
                Finish(error);
                yield break;
            }
            yield return new WaitForSecondsRealtime(3f);
            Step("Card loaded");

            object outfit;
            if (request.TryGet("outfit", out outfit) && outfit != null)
            {
                MakerAPI.GetCharacterControl().ChangeCoordinateTypeAndReload((ChaFileDefine.CoordinateType)(int)(double)outfit);
                yield return new WaitForSecondsRealtime(2f);
            }

            object face;
            if (request.TryGet("face", out face) && face is JsonObject)
            {
                SetFace(MakerAPI.GetCharacterControl(), (JsonObject)face);
                yield return new WaitForSecondsRealtime(1f);
            }

            object dump;
            if (request.TryGet("dump_shaders", out dump) && dump != null)
            {
#if KKS
                var bundles = new List<string>();
                object names;
                if (request.TryGet("dump_bundles", out names) && names is JsonArray)
                {
                    foreach (var name in (JsonArray)names)
                    {
                        bundles.Add((string)name);
                    }
                }
                Kks.DumpShaders((string)dump, bundles);
                Plugin.Log.LogInfo("Wrote the shader table to " + dump);
#endif
            }

            object probe;
            if (request.TryGet("probe_corrections", out probe) && probe != null)
            {
                try
                {
                    var cha = MakerAPI.GetCharacterControl();
                    // Only Studio gives a Character its ExpressionBone; the maker and the main game
                    // leave the correction bones to the animations.
                    if (cha.expression == null)
                    {
                        cha.InitializeExpression();
                    }
                    var expression = cha.expression;
                    CorrectionProbe.Run(cha.objTop.transform, () => expression.LateUpdate(), (string)request["probe_poses"], (string)probe);
                    Finish(null);
                }
                catch (Exception e)
                {
                    Finish("The correction probe failed: " + e);
                }
                yield break;
            }

            object list;
            if (request.TryGet("list_heads", out list) && list != null)
            {
                try
                {
                    File.WriteAllText((string)list, JsonWriter.Write(FaceTypes(), true), new UTF8Encoding(false));
                    Finish(null);
                }
                catch (Exception e)
                {
                    Finish("The face types couldn't be listed: " + e.Message);
                }
                yield break;
            }

            object heads;
            if (request.TryGet("heads", out heads) && heads != null)
            {
                yield return plugin.StartCoroutine(ExportHeads(heads));
                yield break;
            }

            Step("Exporting");
            object symmetry;
            plugin.ProbeSymmetry = request.TryGet("probe_symmetry", out symmetry) ? (string)symmetry : null;
            BundleExport export = null;
            KkAdapter adapter = null;
            yield return plugin.StartCoroutine(plugin.Export(Options(), (string)request["output"], (e, a) => { export = e; adapter = a; }));
            if (adapter != null)
            {
                var warnings = new JsonArray();
                warnings.AddRange(adapter.Warnings.ConvertAll(w => (object)w));
                result.Add("warnings", warnings);
                var info = new JsonArray();
                info.AddRange(adapter.Info.ConvertAll(w => (object)w));
                result.Add("info", info);
            }
            if (export == null)
            {
                Finish(plugin.Status);
            }
            else if (export.State != ExportState.Succeeded)
            {
                result.Add("bundle", export.BundlePath);
                Finish(plugin.Status);
            }
            else
            {
                result.Add("bundle", export.BundlePath);
                Finish(null);
            }
        }

        /// <summary>The female face types the game lists, the game's own and the mods' (list category bo_head).</summary>
        private static Dictionary<int, ListInfoBase> FaceTypeInfos()
        {
            return MakerAPI.GetCharacterControl().lstCtrl.GetCategoryInfo(ChaListDefine.CategoryNo.bo_head);
        }

        private static JsonArray FaceTypes()
        {
            var infos = FaceTypeInfos();
            var ids = new List<int>(infos.Keys);
            ids.Sort();
            var list = new JsonArray();
            foreach (var id in ids)
            {
                var info = infos[id];
                list.Add(new JsonObject().Add("key", FaceTypeKey(info)).Add("id", id).Add("name", info.Name)
                    .Add("bundle", info.GetInfo(ChaListDefine.KeyType.MainAB)));
            }
            return list;
        }

        /// <summary>
        /// Eight hex digits from everything the face type's list entry says but its id (FNV-1a), so the
        /// same face type has the same key in every launch; two entries that differ only in their id are
        /// the same head.
        /// </summary>
        private static string FaceTypeKey(ListInfoBase info)
        {
            var keys = new List<int>(info.dictInfo.Keys);
            keys.Sort();
            var text = new StringBuilder();
            foreach (var k in keys)
            {
                if (k != (int)ChaListDefine.KeyType.ID)
                {
                    text.Append(k).Append('=').Append(info.dictInfo[k]).Append('\n');
                }
            }
            uint hash = 2166136261;
            foreach (var b in Encoding.UTF8.GetBytes(text.ToString()))
            {
                hash = (hash ^ b) * 16777619;
            }
            return hash.ToString("x8");
        }

        /// <summary>
        /// Exports the loaded card once per face type in `heads` ("all" or a list of keys), each into
        /// output/head &lt;key&gt;. A face type that fails doesn't stop the others.
        /// </summary>
        private IEnumerator ExportHeads(object heads)
        {
            var infos = FaceTypeInfos();
            var byKey = new Dictionary<string, ListInfoBase>();
            var all = new List<int>(infos.Keys);
            all.Sort();
            var allKeys = new List<string>();
            foreach (var id in all)
            {
                var info = infos[id];
                var key = FaceTypeKey(info);
                if (!byKey.ContainsKey(key))
                {
                    byKey[key] = info;
                    allKeys.Add(key);
                }
            }
            var keys = new List<string>();
            if (heads is string && (string)heads == "all")
            {
                keys = allKeys;
            }
            else if (heads is JsonArray)
            {
                foreach (var key in (JsonArray)heads)
                {
                    keys.Add((string)key);
                }
            }
            else
            {
                Finish("\"heads\" must be \"all\" or a list of face type keys");
                yield break;
            }

            var cha = MakerAPI.GetCharacterControl();
            var output = (string)request["output"];
            var done = new JsonArray();
            int failed = 0;
            foreach (var key in keys)
            {
                var entry = new JsonObject().Add("key", key);
                done.Add(entry);
                ListInfoBase info;
                if (!byKey.TryGetValue(key, out info))
                {
                    entry.Add("name", null).Add("state", "failed").Add("error", "The game lists no face type " + key);
                    failed++;
                    continue;
                }
                int id = info.Id;
                entry.Add("id", id).Add("name", info.Name);
                Step("Face type " + key + " (" + info.Name + "), " + done.Count + " of " + keys.Count);
                string error = null;
                try
                {
                    cha.ChangeHead(id, true);
                }
                catch (Exception e)
                {
                    error = "The face type couldn't be put on: " + e.Message;
                }
                if (error == null)
                {
                    // As long as the auto-export waits for a loaded card to settle.
                    yield return new WaitForSecondsRealtime(3f);
                    if (cha.fileFace.headId != id)
                    {
                        error = "The game kept face type " + cha.fileFace.headId;
                    }
                }
                BundleExport export = null;
                if (error == null)
                {
                    yield return plugin.StartCoroutine(plugin.Export(Options(), Path.Combine(output, "head " + key), (e, a) => export = e));
                    if (export == null || export.State != ExportState.Succeeded)
                    {
                        error = plugin.Status;
                    }
                }
                if (export != null)
                {
                    entry.Add("bundle", export.BundlePath);
                }
                entry.Add("state", error == null ? "succeeded" : "failed").Add("error", error);
                if (error != null)
                {
                    failed++;
                    Plugin.Log.LogWarning("Face type " + key + " failed: " + error);
                }
            }
            result.Add("heads", done);
            Finish(failed == 0 ? null : failed + " of " + keys.Count + " face types failed");
        }

        private static void Step(string what)
        {
            Plugin.Log.LogInfo("Auto-export: " + what + " (time scale " + Time.timeScale + ")");
        }

        /// <summary>The "face" request member: blinking first, since turning it off opens the eyes all the way.</summary>
        private static void SetFace(ChaControl cha, JsonObject face)
        {
            object v;
            if (face.TryGet("blink", out v) && v is bool)
            {
                cha.ChangeEyesBlinkFlag((bool)v);
            }
            if (face.TryGet("eyes_ptn", out v) && v is double)
            {
                cha.ChangeEyesPtn((int)(double)v, false);
            }
            if (face.TryGet("eyes_open", out v) && v is double)
            {
                cha.ChangeEyesOpenMax((float)(double)v);
            }
            if (face.TryGet("eyebrow_open", out v) && v is double)
            {
                cha.ChangeEyebrowOpenMax((float)(double)v);
            }
            Step("Face set: blink " + cha.GetEyesBlinkFlag() + ", eye pattern " + cha.GetEyesPtn() + ", eyes open " + cha.GetEyesOpenMax() + ", eyebrows open " + cha.GetEyebrowOpenMax());
        }

        private ExportOptions Options()
        {
            var options = plugin.CurrentOptions();
            object value;
            if (!request.TryGet("options", out value) || !(value is JsonObject))
            {
                return options;
            }
            var o = (JsonObject)value;
            options.AllOutfits = Flag(o, "all_outfits", options.AllOutfits);
            options.AllVariations = Flag(o, "all_variations", options.AllVariations);
            options.Physics = Flag(o, "physics", options.Physics);
            options.EnabledShapeKeys = Flag(o, "enabled_shape_keys", options.EnabledShapeKeys);
            options.CurrentPose = Flag(o, "current_pose", options.CurrentPose);
            return options;
        }

        private static bool Flag(JsonObject o, string name, bool fallback)
        {
            object v;
            return o.TryGet(name, out v) && v is bool ? (bool)v : fallback;
        }

        private void Finish(string error)
        {
            result.Add("state", error == null ? "succeeded" : "failed");
            result.Add("error", error);
            try
            {
                File.WriteAllText(ResultPath, JsonWriter.Write(result, true), new UTF8Encoding(false));
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Couldn't write " + ResultPath + ": " + e.Message);
            }
            Plugin.Log.LogInfo("Auto-export finished: " + (error ?? "succeeded") + ". Quitting.");
            Application.Quit();
        }
    }
}
