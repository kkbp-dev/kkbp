"""Thai. English string -> translation; see the package's docstring for what belongs here.

Every entry is unreviewed: none has been checked by a native speaker yet (issue #2).
"""

TRANSLATIONS = {
    # The panel
    "Import Options": "ตัวเลือกการนำเข้า",
    "Pillow is required. Install it with the buttons below.": "จำเป็นต้องมี Pillow ติดตั้งได้จากแผง KKBP",
    "Import Export Bundle": "นำเข้าชุดส่งออก",
    "No Step or Hook declares an option yet.": "ยังไม่มีขั้นตอนหรือฮุกใดประกาศตัวเลือก",
    "No hook scripts loaded": "ไม่ได้โหลดสคริปต์ฮุก",
    "no Hooks": "ไม่มีฮุก",
    "not loaded": "ไม่ได้โหลด",
    "Blender's glTF importer isn't available. Enable the \"glTF 2.0 format\" add-on in Preferences.":
        "ตัวนำเข้า glTF ของ Blender ใช้งานไม่ได้ ให้เปิดใช้ส่วนเสริม \"glTF 2.0 format\" ในการตั้งค่า",

    # Preferences
    "Run this Hook after each import": "เรียกใช้ฮุกนี้หลังการนำเข้าทุกครั้ง",
    "Override linked Characters": "โอเวอร์ไรด์ตัวละครที่ลิงก์",
    "When a Character's Collection is linked into a file, by dropping its asset or with File > Link, make it a library override that can be edited, as Library Override > Make > Selected & Content does":
        "เมื่อคอลเลกชันของตัวละครถูกลิงก์เข้าไฟล์ ด้วยการลากแอสเซ็ตมาวางหรือผ่าน File > Link ให้ทำเป็นไลบรารีโอเวอร์ไรด์ที่แก้ไขได้ เหมือน Library Override > Make > Selected & Content",
    "Hooks folder": "โฟลเดอร์ฮุก",
    "Every .py file in this folder is loaded as a Hook script. There is no default folder":
        "ไฟล์ .py ทุกไฟล์ในโฟลเดอร์นี้จะถูกโหลดเป็นสคริปต์ฮุก ไม่มีโฟลเดอร์เริ่มต้น",
    "User Hooks run after the built-in Hooks, in this order:": "ฮุกของผู้ใช้ทำงานหลังฮุกในตัว ตามลำดับนี้:",
    "Import Option defaults": "ค่าเริ่มต้นของตัวเลือกการนำเข้า",
    "Import Option defaults: the built-in ones": "ค่าเริ่มต้นของตัวเลือกการนำเข้า: ค่าในตัว",
    "Move Hook": "ย้ายฮุก",
    "Move the selected Hook up or down the running order": "ย้ายฮุกที่เลือกขึ้นหรือลงในลำดับการทำงาน",
    "Forget Hook": "นำฮุกออกจากรายการ",
    "Remove the selected Hook from the list. It comes back, at the end, if it is loaded again":
        "นำฮุกที่เลือกออกจากรายการ หากถูกโหลดอีกครั้ง ฮุกจะกลับมาอยู่ท้ายรายการ",
    "Use the built-in defaults": "ใช้ค่าเริ่มต้นในตัว",
    "Forget the saved Import Option defaults": "ล้างค่าเริ่มต้นของตัวเลือกการนำเข้าที่บันทึกไว้",

    # Importing
    "Import manifest.json": "นำเข้า manifest.json",
    "Import a Character from an Export Bundle: choose its manifest.json, or open its folder and import with no file chosen":
        "นำเข้าตัวละครจากชุดส่งออก: เลือก manifest.json ของชุดนั้น หรือเปิดโฟลเดอร์ของชุดแล้วนำเข้าโดยไม่เลือกไฟล์",
    "Download Pillow": "ติดตั้ง Pillow",
    "Download Pillow {version} from PyPI with Blender's pip and install it into KKBP":
        "ดาวน์โหลด Pillow {version} จาก PyPI ด้วย pip ของ Blender แล้วติดตั้งลงใน KKBP",
    "Online access is turned off in Blender's Preferences. Download Pillow anyway?":
        "การเข้าถึงออนไลน์ถูกปิดอยู่ในการตั้งค่าของ Blender จะดาวน์โหลด Pillow ต่อไปหรือไม่?",
    "Install Pillow from local file": "ติดตั้ง Pillow จากไฟล์",
    "Install a Pillow wheel (.whl) you downloaded yourself, for this Blender's Python and platform":
        "ติดตั้งไฟล์ wheel ของ Pillow (.whl) ที่คุณดาวน์โหลดเอง สำหรับ Python และแพลตฟอร์มของ Blender นี้",
    "Reload Hooks": "โหลดฮุกใหม่",
    "Load the scripts in the hooks folder again": "โหลดสคริปต์ในโฟลเดอร์ฮุกอีกครั้ง",
    "Open KKBP Log": "เปิดบันทึกของ KKBP",
    "Open the last import's log (kkbp_cache/log/log.txt in the Export Bundle) in your text editor":
        "เปิดบันทึกของการนำเข้าครั้งล่าสุด (kkbp_cache/log/log.txt ในชุดส่งออก) ในโปรแกรมแก้ไขข้อความ",
    "Save as Defaults": "บันทึกเป็นค่าเริ่มต้น",
    "Use this scene's Import Options as the defaults for new scenes and scripted imports":
        "ใช้ตัวเลือกการนำเข้าของฉากนี้เป็นค่าเริ่มต้นสำหรับฉากใหม่และการนำเข้าผ่านสคริปต์",

    # Import Options
    "Delete default scene": "ลบฉากเริ่มต้น",
    "Deletes the cube, camera and light of Blender's startup file, if the file holds nothing else but imported Characters":
        "ลบลูกบาศก์ กล้อง และไฟของไฟล์เริ่มต้นของ Blender หากในไฟล์ไม่มีอะไรนอกจากตัวละครที่นำเข้า",
    "Which shaders the Character's materials use": "วัสดุของตัวละครใช้เชดเดอร์ใด",
    "Keeps the Eevee shaders": "คงเชดเดอร์ Eevee ไว้",
    "Uses a modified shader setup for Eevee": "ใช้ชุดเชดเดอร์ที่ปรับแต่งสำหรับ Eevee",
    "Cycles (toon)": "Cycles (ตูน)",
    "Toon shaders for Cycles": "เชดเดอร์ตูนสำหรับ Cycles",
    "Cycles (classic)": "Cycles (คลาสสิก)",
    "The classic shaders for Cycles": "เชดเดอร์คลาสสิกสำหรับ Cycles",
    "A very simple material setup": "ชุดวัสดุแบบเรียบง่ายมาก",
    "Separate clothing": "แยกเสื้อผ้า",
    "Each piece of clothing is its own object, named by its material":
        "เสื้อผ้าแต่ละชิ้นเป็นวัตถุของตัวเอง ตั้งชื่อตามวัสดุ",
    "Use outlines": "ใช้เส้นขอบ",
    "Gives the body, hair and clothes an outline material for each of their materials":
        "เพิ่มวัสดุเส้นขอบให้ลำตัว ผม และเสื้อผ้า สำหรับวัสดุแต่ละชิ้น",
    "Face cards": "การ์ดใบหน้า",
    "Adds 2D eye and mouth cards in front of the face, with the Character's eye textures. Their Collection starts hidden":
        "เพิ่มการ์ดตาและปากแบบ 2D ไว้หน้าใบหน้า โดยใช้เท็กซ์เจอร์ตาของตัวละคร คอลเลกชันของการ์ดจะถูกซ่อนไว้ตอนเริ่มต้น",
    "SFW mode": "โหมด SFW",
    "Attempts to cover up some NSFW things": "พยายามปกปิดสิ่งที่เป็น NSFW บางส่วน",
    "Import for": "นำเข้าสำหรับ",
    "Blender (Rigify)": "Blender (Rigify)",
    "What the Character is for: animating in Blender, or another program":
        "ตัวละครนี้ใช้ทำอะไร: แอนิเมชันใน Blender หรือโปรแกรมอื่น",
    "A Rigify control rig, for animating in Blender": "ริกควบคุม Rigify สำหรับทำแอนิเมชันใน Blender",
    "FBX export": "ส่งออก FBX",
    "FBX options": "ตัวเลือก FBX",
    "The game's skeleton, named and simplified for another program, with an atlas and an FBX exporter on its Collection":
        "โครงกระดูกของเกม ตั้งชื่อและทำให้ง่ายขึ้นสำหรับโปรแกรมอื่น พร้อมแอตลาสและตัวส่งออก FBX บนคอลเลกชันของมัน",
    "Blender (FK armature)": "Blender (อาร์มาเจอร์ FK)",
    "The game's skeleton as a plain armature": "โครงกระดูกของเกมเป็นอาร์มาเจอร์ธรรมดา",
    "Low poly clothes and hair": "เสื้อผ้าและผมแบบโลว์โพลี",
    "Sun": "ดวงอาทิตย์",
    "Gives the character a sun lamp of its own, which lights only this character": "ให้ตัวละครมีไฟดวงอาทิตย์ของตัวเอง ซึ่งส่องสว่างเฉพาะตัวละครนี้",
    "Adds a copy of each Outfit's clothes and hair with fewer faces and no outline, in a hidden Collection beside the Outfit's, for smoother playback":
        "เพิ่มสำเนาเสื้อผ้าและผมของแต่ละชุดที่มีหน้าน้อยลงและไม่มีเส้นขอบ ในคอลเลกชันที่ซ่อนไว้ข้างคอลเลกชันของชุด เพื่อให้เล่นภาพเคลื่อนไหวได้ลื่นขึ้น",
    "No low poly copies": "ไม่มีสำเนาโลว์โพลี",
    "Light (50%)": "เบา (50%)",
    "Medium (25%)": "ปานกลาง (25%)",
    "Strong (10%)": "มาก (10%)",
    "The copies keep half of the faces": "สำเนาเก็บหน้าไว้ครึ่งหนึ่ง",
    "The copies keep a quarter of the faces": "สำเนาเก็บหน้าไว้หนึ่งในสี่",
    "The copies keep a tenth of the faces": "สำเนาเก็บหน้าไว้หนึ่งในสิบ",
    "Separate eyes": "แยกดวงตา",
    "Moves the eyes and eyebrows out of Body into their own objects, with their shape keys following Body's, so they can show through the hair with the compositor":
        "ย้ายดวงตาและคิ้วออกจาก Body ไปเป็นวัตถุของตัวเอง โดยให้ชีปคีย์ตามของ Body เพื่อให้แสดงทะลุผมได้ด้วยคอมโพสิเตอร์",

    # The built-in Hooks' names, as the panel lists them
    "Outlines": "เส้นขอบ",
    "Low poly": "โลว์โพลี",
    "Separate Eyes": "แยกดวงตา",
    "Separate Clothing": "แยกเสื้อผ้า",
    "Convert shaders": "แปลงเชดเดอร์",

    # Tools
    "Merge Weights": "รวมน้ำหนัก",
    "Gives the selected bones' weights to their parents and deletes the bones":
        "ย้ายน้ำหนักของกระดูกที่เลือกไปให้กระดูกแม่ แล้วลบกระดูกเหล่านั้น",
    "Export Prep": "เตรียมส่งออก",
    "Readies a Character imported with the FK armature for another program, in place: bone names, a simpler skeleton, an atlas, and an FBX exporter on its Collection":
        "เตรียมตัวละครที่นำเข้าด้วยอาร์มาเจอร์ FK สำหรับโปรแกรมอื่นในที่เดิม: ชื่อกระดูก โครงกระดูกที่ง่ายขึ้น แอตลาส และตัวส่งออก FBX บนคอลเลกชันของมัน",
    "Names and arranges the bones for this program": "ตั้งชื่อและจัดเรียงกระดูกสำหรับโปรแกรมนี้",
    "Make Atlas": "สร้างแอตลาส",
    "Save FBX file": "บันทึกไฟล์ FBX",
    "Saves the Character's FBX with the exporters on its Collection (Export All), then opens the folder it is saved in":
        "บันทึก FBX ของตัวละครด้วยตัวส่งออกบนคอลเลกชันของมัน (ส่งออกทั้งหมด) แล้วเปิดโฟลเดอร์ที่บันทึกไว้",
    "Makes an Export-ready Character's materials for export: atlases, or a plain material each. The KK shaders are then gone, so colours can no longer be changed with Edit Material":
        "ทำวัสดุของตัวละครที่พร้อมส่งออกให้ใช้ส่งออกได้: แอตลาส หรือวัสดุธรรมดาอย่างละหนึ่ง จากนั้นเชดเดอร์ KK จะหายไป จึงเปลี่ยนสีด้วยแก้ไขวัสดุไม่ได้อีก",
    "Atlas": "แอตลาส",
    "Largest atlas": "แอตลาสใหญ่สุด",
    "An object whose atlas would be wider than this gets several atlases. Nothing is scaled down":
        "วัตถุที่แอตลาสจะกว้างกว่านี้จะได้แอตลาสหลายแผ่น ไม่มีการย่อขนาดใด ๆ",
    "Koikatsu": "Koikatsu",
    "No change": "ไม่เปลี่ยนแปลง",
    "Very simple": "เรียบง่ายมาก",
    "Merges the deform details, the face and the tongue into their parents":
        "รวมกระดูกรายละเอียดการเปลี่ยนรูป ใบหน้า และลิ้นเข้ากับกระดูกแม่",
    "Merges the helper bones only": "รวมเฉพาะกระดูกตัวช่วย",
    "Keeps every bone": "เก็บกระดูกทุกชิ้นไว้",
    "One atlas each for the light, dark and normal textures":
        "แอตลาสอย่างละหนึ่งแผ่นสำหรับเท็กซ์เจอร์สว่าง มืด และนอร์มัล",
    "Atlas without the eyes": "แอตลาสไม่รวมดวงตา",
    "As Atlas, with the eyes keeping their own textures": "เหมือนแอตลาส แต่ดวงตาใช้เท็กซ์เจอร์ของตัวเอง",
    "Atlas of every texture": "แอตลาสของทุกเท็กซ์เจอร์",
    "As Atlas, with the detail, alpha and colour masks too": "เหมือนแอตลาส และรวมมาสก์รายละเอียด อัลฟา และสีด้วย",
    "No atlas": "ไม่ใช้แอตลาส",
    "Each material gets a plain material with its own light and normal textures. Make Atlas can still make an atlas later":
        "แต่ละวัสดุได้วัสดุธรรมดาที่ใช้เท็กซ์เจอร์สว่างและนอร์มอลของตัวเอง ปุ่มสร้างแอตลาสยังสร้างแอตลาสภายหลังได้",
    "Later": "ภายหลัง",
    "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools panel makes the materials for export":
        "เก็บเชดเดอร์ KK ไว้ เพื่อให้ยังเปลี่ยนสีได้ ปุ่มสร้างแอตลาสในแผงเครื่องมือจะทำวัสดุสำหรับส่งออก",
    "Body mask": "มาสก์ร่างกาย",
    "Shown outfit": "ชุดที่แสดง",
    "The body atlas hides the skin under the shown outfit's clothes": "แอตลาสร่างกายซ่อนผิวใต้เสื้อผ้าของชุดที่แสดง",
    "The body atlas shows the skin everywhere": "แอตลาสร่างกายแสดงผิวทุกที่",
    "Every outfit": "ทุกชุด",
    "As Shown outfit, and a body atlas for each outfit is saved as a picture beside the FBX, to swap in":
        "เหมือนชุดที่แสดง และบันทึกแอตลาสร่างกายของแต่ละชุดเป็นรูปภาพข้างไฟล์ FBX เพื่อสลับใช้",
    "Run Hook": "เรียกใช้ฮุก",
    "Runs a Hook, such as Rigify, on a Character imported without it":
        "เรียกใช้ฮุก เช่น Rigify กับตัวละครที่นำเข้าโดยไม่ได้ใช้ฮุกนั้น",
    "Built in": "ในตัว",
    "Bulk Import": "นำเข้าจำนวนมาก",
    "Imports every Export Bundle in a folder, each in its own Blender in the background, and saves a .blend beside each bundle folder":
        "นำเข้าชุดส่งออกทุกชุดในโฟลเดอร์ แต่ละชุดใน Blender ของตัวเองเบื้องหลัง แล้วบันทึก .blend ไว้ข้างโฟลเดอร์ของแต่ละชุด",
    "Puts a Koikatsu .fbx animation on the Character's Rigify rig as a new action":
        "ใส่แอนิเมชัน .fbx ของ Koikatsu ลงบนริก Rigify ของตัวละครเป็นแอ็กชันใหม่",
    "Lengthen arms": "ยืดแขน",
    "Makes the arms 5% longer, which looks closer to the game in some poses":
        "ทำให้แขนยาวขึ้น 5% ซึ่งดูใกล้เคียงกับในเกมมากขึ้นในบางท่า",
    "Snap IKs": "สแนป IK",
    "Snaps the rig's IK controls to their FK pose and switches the limbs to IK":
        "สแนปตัวควบคุม IK ของริกไปยังท่า FK และสลับแขนขาไปใช้ IK",

    # Edit Material
    "Saturate": "ปรับความอิ่มสี",
    "What Edit Material does with the colours: Shown colours for a material that follows the game's shaders, Saturate for one from a modded shader":
        "สิ่งที่แก้ไขวัสดุทำกับสี: สีที่แสดงสำหรับวัสดุที่ทำตามเชดเดอร์ของเกม ปรับความอิ่มสีสำหรับวัสดุจากเชดเดอร์ม็อด",
    "Shown colours": "สีที่แสดง",
    "Each colour is the colour as it shows, so the eyedropper can pick it":
        "แต่ละสีคือสีตามที่แสดง เพื่อให้ใช้หลอดดูดสีเลือกได้",
    "Each colour is the game's own value, which shows graded and stronger":
        "แต่ละสีคือค่าดั้งเดิมของเกม ซึ่งแสดงผลหลังปรับสีและเข้มกว่า",
    "Don't saturate": "ไม่ปรับความอิ่มสี",
    "Edit Material": "แก้ไขวัสดุ",
    "Swaps the active material for an editable one that rebuilds the game's colouring, so its colours can be changed and saved":
        "สลับวัสดุที่ใช้งานอยู่เป็นวัสดุที่แก้ไขได้ ซึ่งสร้างการลงสีของเกมขึ้นใหม่ เพื่อให้เปลี่ยนสีและบันทึกได้",
    "Cancel": "ยกเลิก",
    "Puts the original material back and drops the changes": "นำวัสดุเดิมกลับมาและทิ้งการเปลี่ยนแปลง",
    "Starts the edit again from the Export Bundle": "เริ่มการแก้ไขใหม่จากชุดส่งออก",
    "Bakes the edited colours into the original material's light and dark textures":
        "เบกสีที่แก้ไขลงในเท็กซ์เจอร์สว่างและมืดของวัสดุเดิม",
    "Link Hair": "ลิงก์ผม",
    "Puts every hair material into edit with the active hair material's settings":
        "ทำให้วัสดุผมทั้งหมดเข้าสู่การแก้ไขด้วยการตั้งค่าของวัสดุผมที่ใช้งานอยู่",
    # The Face panel (the Rigify Hook's face rig)
    "Face Preset": "พรีเซ็ตใบหน้า",
    "Poses the face as this emotion. Shift-click adds it on top of the face as it is": "ทำให้ใบหน้าแสดงอารมณ์นี้ Shift+คลิกเพื่อเพิ่มทับใบหน้าปัจจุบัน",
    "Add": "เพิ่ม",
    "Adds the preset on top of the face as it is": "เพิ่มพรีเซ็ตทับใบหน้าปัจจุบัน",
    "Reset Face": "รีเซ็ตใบหน้า",
    "Puts every face control back and every face slider to 0": "คืนตัวควบคุมใบหน้าทั้งหมดและตั้งแถบเลื่อนใบหน้าทั้งหมดเป็น 0",
    "Key Face": "ใส่คีย์ใบหน้า",
    "Keys every face control and face slider at the current frame": "ใส่คีย์ให้ตัวควบคุมและแถบเลื่อนใบหน้าทั้งหมดที่เฟรมปัจจุบัน",
    "Emotions": "อารมณ์",
    "Eyes": "ดวงตา",
    "More Expressions": "การแสดงออกอื่น ๆ",
    "Strength": "ความแรง",
    "Shift-click adds on top": "Shift+คลิกเพื่อเพิ่มทับ",
    "Target follows head": "เป้าหมายตามศีรษะ",
    "Lids follow gaze": "เปลือกตาตามสายตา",
    "Iris size": "ขนาดม่านตา",
    "Neutral": "ปกติ",
    "Happy": "มีความสุข",
    "Laugh": "หัวเราะ",
    "Gentle smile": "ยิ้มอ่อน",
    "Sad": "เศร้า",
    "Crying": "ร้องไห้",
    "Angry": "โกรธ",
    "Surprised": "ประหลาดใจ",
    "Embarrassed": "เขิน",
    "Smug": "ภูมิใจในตัวเอง",
    "Sleepy": "ง่วงนอน",
    "Pained": "เจ็บปวด",
    "Brows": "คิ้ว",
    "Mouth": "ปาก",
    "Tears": "น้ำตา",
}

# In the "KKBP" translation context, where Blender's own word means something else.
IN_CONTEXT = {
    "Face": "ใบหน้า",
    "Hooks": "ฮุก",
    "Hook": "ฮุก",
}
