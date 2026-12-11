"""Indonesian. English string -> translation; see the package's docstring for what belongs here.

Every entry is unreviewed: none has been checked by a native speaker yet (issue #2).
"""

TRANSLATIONS = {
    # The panel
    "Import Options": "Opsi Impor",
    "Pillow is required. Install it with the buttons below.": "Pillow diperlukan. Pasang dari panel KKBP.",
    "Import Export Bundle": "Impor Bundel Ekspor",
    "No Step or Hook declares an option yet.": "Belum ada Langkah atau Hook yang mendeklarasikan opsi.",
    "No hook scripts loaded": "Tidak ada skrip hook yang dimuat",
    "no Hooks": "tidak ada Hook",
    "not loaded": "tidak dimuat",
    "Blender's glTF importer isn't available. Enable the \"glTF 2.0 format\" add-on in Preferences.":
        "Pengimpor glTF Blender tidak tersedia. Aktifkan add-on \"glTF 2.0 format\" di Preferensi.",

    # Preferences
    "Run this Hook after each import": "Jalankan Hook ini setelah setiap impor",
    "Override linked Characters": "Override Karakter yang ditautkan",
    "When a Character's Collection is linked into a file, by dropping its asset or with File > Link, make it a library override that can be edited, as Library Override > Make > Selected & Content does":
        "Saat Collection Karakter ditautkan ke file, dengan menjatuhkan asetnya atau lewat File > Link, jadikan library override yang bisa diedit, seperti Library Override > Make > Selected & Content",
    "Hooks folder": "Folder hook",
    "Every .py file in this folder is loaded as a Hook script. There is no default folder":
        "Setiap file .py di folder ini dimuat sebagai skrip Hook. Tidak ada folder bawaan",
    "User Hooks run after the built-in Hooks, in this order:":
        "Hook pengguna dijalankan setelah Hook bawaan, dengan urutan ini:",
    "Import Option defaults": "Nilai bawaan Opsi Impor",
    "Import Option defaults: the built-in ones": "Nilai bawaan Opsi Impor: nilai bawaan asli",
    "Move Hook": "Pindahkan Hook",
    "Move the selected Hook up or down the running order":
        "Pindahkan Hook terpilih ke atas atau ke bawah dalam urutan jalan",
    "Forget Hook": "Lupakan Hook",
    "Remove the selected Hook from the list. It comes back, at the end, if it is loaded again":
        "Menghapus Hook terpilih dari daftar. Hook itu muncul lagi di akhir daftar jika dimuat kembali",
    "Use the built-in defaults": "Gunakan nilai bawaan asli",
    "Forget the saved Import Option defaults": "Lupakan nilai bawaan Opsi Impor yang tersimpan",

    # Importing
    "Import manifest.json": "Impor manifest.json",
    "Import a Character from an Export Bundle: choose its manifest.json, or open its folder and import with no file chosen":
        "Mengimpor Karakter dari Bundel Ekspor: pilih manifest.json-nya, atau buka foldernya dan impor tanpa memilih file",
    "Download Pillow": "Pasang Pillow",
    "Download Pillow {version} from PyPI with Blender's pip and install it into KKBP":
        "Unduh Pillow {version} dari PyPI dengan pip milik Blender dan pasang ke KKBP",
    "Online access is turned off in Blender's Preferences. Download Pillow anyway?":
        "Akses daring dimatikan di Preferensi Blender. Tetap unduh Pillow?",
    "Install Pillow from local file": "Pasang Pillow dari File",
    "Install a Pillow wheel (.whl) you downloaded yourself, for this Blender's Python and platform":
        "Pasang wheel Pillow (.whl) yang Anda unduh sendiri, untuk Python dan platform Blender ini",
    "Reload Hooks": "Muat Ulang Hook",
    "Load the scripts in the hooks folder again": "Muat lagi skrip di folder hook",
    "Open KKBP Log": "Buka Log KKBP",
    "Open the last import's log (kkbp_cache/log/log.txt in the Export Bundle) in your text editor":
        "Buka log impor terakhir (kkbp_cache/log/log.txt di Bundel Ekspor) di editor teks Anda",
    "Save as Defaults": "Simpan sebagai Bawaan",
    "Use this scene's Import Options as the defaults for new scenes and scripted imports":
        "Gunakan Opsi Impor adegan ini sebagai bawaan untuk adegan baru dan impor lewat skrip",

    # Import Options
    "Delete default scene": "Hapus adegan bawaan",
    "Deletes the cube, camera and light of Blender's startup file, if the file holds nothing else but imported Characters":
        "Menghapus kubus, kamera, dan lampu dari file awal Blender, jika file tidak berisi apa pun selain Karakter yang diimpor",
    "Which shaders the Character's materials use": "Shader yang dipakai material Karakter",
    "Keeps the Eevee shaders": "Mempertahankan shader Eevee",
    "Uses a modified shader setup for Eevee": "Memakai susunan shader yang dimodifikasi untuk Eevee",
    "Cycles (toon)": "Cycles (toon)",
    "Toon shaders for Cycles": "Shader toon untuk Cycles",
    "Cycles (classic)": "Cycles (klasik)",
    "The classic shaders for Cycles": "Shader klasik untuk Cycles",
    "A very simple material setup": "Susunan material yang sangat sederhana",
    "Separate clothing": "Pisahkan pakaian",
    "Each piece of clothing is its own object, named by its material":
        "Tiap potong pakaian menjadi objek sendiri, dinamai menurut materialnya",
    "Use outlines": "Gunakan garis luar",
    "Gives the body, hair and clothes an outline material for each of their materials":
        "Memberi badan, rambut, dan pakaian satu material garis luar untuk tiap materialnya",
    "Face cards": "Kartu wajah",
    "Adds 2D eye and mouth cards in front of the face, with the Character's eye textures. Their Collection starts hidden":
        "Menambahkan kartu mata dan mulut 2D di depan wajah, dengan tekstur mata Karakter. Koleksinya awalnya tersembunyi",
    "SFW mode": "Mode SFW",
    "Attempts to cover up some NSFW things": "Mencoba menutupi beberapa hal NSFW",
    "Import for": "Impor untuk",
    "Blender (Rigify)": "Blender (Rigify)",
    "What the Character is for: animating in Blender, or another program":
        "Untuk apa karakter ini: animasi di Blender, atau program lain",
    "A Rigify control rig, for animating in Blender": "Rig kontrol Rigify, untuk animasi di Blender",
    "FBX export": "Ekspor FBX",
    "FBX options": "Opsi FBX",
    "The game's skeleton, named and simplified for another program, with an atlas and an FBX exporter on its Collection":
        "Kerangka game, dinamai dan disederhanakan untuk program lain, dengan atlas dan pengekspor FBX di koleksinya",
    "Blender (FK armature)": "Blender (armature FK)",
    "The game's skeleton as a plain armature": "Kerangka game sebagai armature biasa",
    "Low poly clothes and hair": "Pakaian dan rambut low poly",
    "Sun": "Matahari",
    "Gives the character a sun lamp of its own, which lights only this character": "Memberi karakter lampu matahari sendiri, yang hanya menerangi karakter ini",
    "Adds a copy of each Outfit's clothes and hair with fewer faces and no outline, in a hidden Collection beside the Outfit's, for smoother playback":
        "Menambahkan salinan pakaian dan rambut setiap outfit dengan lebih sedikit face dan tanpa garis luar, dalam Collection tersembunyi di samping milik outfit, agar pemutaran lebih lancar",
    "No low poly copies": "Tanpa salinan low poly",
    "Light (50%)": "Ringan (50%)",
    "Medium (25%)": "Sedang (25%)",
    "Strong (10%)": "Kuat (10%)",
    "The copies keep half of the faces": "Salinan menyimpan separuh face",
    "The copies keep a quarter of the faces": "Salinan menyimpan seperempat face",
    "The copies keep a tenth of the faces": "Salinan menyimpan sepersepuluh face",
    "Separate eyes": "Pisahkan mata",
    "Moves the eyes and eyebrows out of Body into their own objects, with their shape keys following Body's, so they can show through the hair with the compositor":
        "Memindahkan mata dan alis dari Body ke objek tersendiri, dengan kunci bentuk yang mengikuti milik Body, sehingga bisa tampil menembus rambut lewat kompositor",

    # The built-in Hooks' names, as the panel lists them
    "Outlines": "Garis luar",
    "Low poly": "Low poly",
    "Separate Eyes": "Pisahkan Mata",
    "Separate Clothing": "Pisahkan pakaian",
    "Convert shaders": "Konversi shader",

    # Tools
    "Merge Weights": "Gabungkan Bobot",
    "Gives the selected bones' weights to their parents and deletes the bones":
        "Memberikan bobot tulang terpilih ke induknya dan menghapus tulang tersebut",
    "Export Prep": "Persiapan Ekspor",
    "Readies a Character imported with the FK armature for another program, in place: bone names, a simpler skeleton, an atlas, and an FBX exporter on its Collection":
        "Menyiapkan karakter yang diimpor dengan armature FK untuk program lain, langsung pada karakternya: nama tulang, kerangka yang lebih sederhana, atlas, dan pengekspor FBX di koleksinya",
    "Names and arranges the bones for this program": "Menamai dan menata tulang untuk program ini",
    "Make Atlas": "Buat Atlas",
    "Save FBX file": "Simpan file FBX",
    "Saves the Character's FBX with the exporters on its Collection (Export All), then opens the folder it is saved in":
        "Menyimpan FBX karakter dengan pengekspor di koleksinya (Ekspor Semua), lalu membuka folder tempat file itu disimpan",
    "Makes an Export-ready Character's materials for export: atlases, or a plain material each. The KK shaders are then gone, so colours can no longer be changed with Edit Material":
        "Membuat material karakter siap ekspor untuk diekspor: atlas, atau satu material sederhana untuk masing-masing. Shader KK lalu hilang, jadi warna tidak bisa lagi diubah dengan Edit Material",
    "Atlas": "Atlas",
    "Largest atlas": "Atlas terbesar",
    "An object whose atlas would be wider than this gets several atlases. Nothing is scaled down":
        "Objek yang atlasnya akan lebih lebar dari ini mendapat beberapa atlas. Tidak ada yang diperkecil",
    "Koikatsu": "Koikatsu",
    "No change": "Tanpa perubahan",
    "Very simple": "Sangat sederhana",
    "Merges the deform details, the face and the tongue into their parents":
        "Menggabungkan detail deformasi, wajah, dan lidah ke induknya",
    "Merges the helper bones only": "Hanya menggabungkan tulang bantu",
    "Keeps every bone": "Mempertahankan semua tulang",
    "One atlas each for the light, dark and normal textures":
        "Satu atlas masing-masing untuk tekstur terang, gelap, dan normal",
    "Atlas without the eyes": "Atlas tanpa mata",
    "As Atlas, with the eyes keeping their own textures": "Seperti Atlas, tetapi mata tetap memakai teksturnya sendiri",
    "Atlas of every texture": "Atlas semua tekstur",
    "As Atlas, with the detail, alpha and colour masks too": "Seperti Atlas, ditambah mask detail, alfa, dan warna",
    "No atlas": "Tanpa atlas",
    "Each material gets a plain material with its own light and normal textures. Make Atlas can still make an atlas later":
        "Setiap material mendapat material sederhana dengan tekstur terang dan normalnya sendiri. Buat Atlas masih bisa membuat atlas nanti",
    "Later": "Nanti",
    "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools panel makes the materials for export":
        "Mempertahankan shader KK, agar warna masih bisa diubah; Buat Atlas di panel Alat membuat material untuk ekspor",
    "Body mask": "Masker tubuh",
    "Shown outfit": "Pakaian yang tampil",
    "The body atlas hides the skin under the shown outfit's clothes":
        "Atlas tubuh menyembunyikan kulit di bawah pakaian yang tampil",
    "The body atlas shows the skin everywhere": "Atlas tubuh menampilkan kulit di mana-mana",
    "Every outfit": "Setiap pakaian",
    "As Shown outfit, and a body atlas for each outfit is saved as a picture beside the FBX, to swap in":
        "Seperti Pakaian yang tampil, dan atlas tubuh untuk setiap pakaian disimpan sebagai gambar di samping FBX, untuk ditukar",
    "Run Hook": "Jalankan Hook",
    "Runs a Hook, such as Rigify, on a Character imported without it":
        "Menjalankan Hook, misalnya Rigify, pada Karakter yang diimpor tanpa Hook itu",
    "Built in": "Bawaan",
    "Bulk Import": "Impor Massal",
    "Imports every Export Bundle in a folder, each in its own Blender in the background, and saves a .blend beside each bundle folder":
        "Mengimpor setiap Bundel Ekspor dalam sebuah folder, masing-masing di Blender tersendiri di latar belakang, dan menyimpan .blend di samping tiap folder bundel",
    "Puts a Koikatsu .fbx animation on the Character's Rigify rig as a new action":
        "Memasang animasi .fbx Koikatsu pada rig Rigify Karakter sebagai aksi baru",
    "Lengthen arms": "Panjangkan lengan",
    "Makes the arms 5% longer, which looks closer to the game in some poses":
        "Membuat lengan 5% lebih panjang, yang pada beberapa pose terlihat lebih mirip dengan game",
    "Snap IKs": "Tempelkan IK",
    "Snaps the rig's IK controls to their FK pose and switches the limbs to IK":
        "Menempelkan kontrol IK rig ke pose FK-nya dan mengalihkan anggota badan ke IK",

    # Edit Material
    "Saturate": "Saturasi",
    "What Edit Material does with the colours: Shown colours for a material that follows the game's shaders, Saturate for one from a modded shader":
        "Apa yang dilakukan Edit Material pada warna: Warna tampil untuk material yang mengikuti shader game, Saturasi untuk material dari shader modifikasi",
    "Shown colours": "Warna tampil",
    "Each colour is the colour as it shows, so the eyedropper can pick it":
        "Setiap warna adalah warna sebagaimana tampak, sehingga pipet dapat mengambilnya",
    "Each colour is the game's own value, which shows graded and stronger":
        "Setiap warna adalah nilai asli game, yang tampak setelah koreksi warna dan lebih kuat",
    "Don't saturate": "Jangan saturasi",
    "Edit Material": "Edit Material",
    "Swaps the active material for an editable one that rebuilds the game's colouring, so its colours can be changed and saved":
        "Menukar material aktif dengan material yang bisa diedit dan membangun ulang pewarnaan game, sehingga warnanya bisa diubah dan disimpan",
    "Cancel": "Batal",
    "Puts the original material back and drops the changes": "Mengembalikan material asli dan membuang perubahan",
    "Starts the edit again from the Export Bundle": "Memulai lagi pengeditan dari Bundel Ekspor",
    "Bakes the edited colours into the original material's light and dark textures":
        "Mem-bake warna hasil edit ke tekstur terang dan gelap material asli",
    "Link Hair": "Tautkan Rambut",
    "Puts every hair material into edit with the active hair material's settings":
        "Memasukkan semua material rambut ke mode edit dengan pengaturan material rambut aktif",
    # The Face panel (the Rigify Hook's face rig)
    "Face Preset": "Preset Wajah",
    "Poses the face as this emotion. Shift-click adds it on top of the face as it is": "Membuat wajah memasang emosi ini. Shift-klik menambahkannya di atas wajah saat ini",
    "Add": "Tambah",
    "Adds the preset on top of the face as it is": "Menambahkan preset di atas wajah saat ini",
    "Reset Face": "Atur Ulang Wajah",
    "Puts every face control back and every face slider to 0": "Mengembalikan semua kontrol wajah dan mengatur semua slider wajah ke 0",
    "Key Face": "Kunci Wajah",
    "Keys every face control and face slider at the current frame": "Memberi keyframe pada semua kontrol dan slider wajah di frame saat ini",
    "Emotions": "Emosi",
    "Eyes": "Mata",
    "More Expressions": "Ekspresi Lain",
    "Strength": "Kekuatan",
    "Shift-click adds on top": "Shift-klik menambahkan di atasnya",
    "Target follows head": "Target mengikuti kepala",
    "Lids follow gaze": "Kelopak mata mengikuti pandangan",
    "Iris size": "Ukuran iris",
    "Neutral": "Netral",
    "Happy": "Senang",
    "Laugh": "Tertawa",
    "Gentle smile": "Senyum lembut",
    "Sad": "Sedih",
    "Crying": "Menangis",
    "Angry": "Marah",
    "Surprised": "Terkejut",
    "Embarrassed": "Malu",
    "Smug": "Sombong",
    "Sleepy": "Mengantuk",
    "Pained": "Kesakitan",
    "Brows": "Alis",
    "Mouth": "Mulut",
    "Tears": "Air mata",
}

# In the "KKBP" translation context, where Blender's own word means something else.
IN_CONTEXT = {
    "Face": "Wajah",
    "Hooks": "Hook",
    "Hook": "Hook",
}
