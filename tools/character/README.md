# MBFit karakteri: üretim hattı

Uygulamadaki `assets/character/**/*.glb` dosyaları bu klasörden üretilir; elle düzenlenmez.

1. `git clone --depth 1 https://github.com/makehumancommunity/makehuman` (gövde verisi, CC0)
2. `git clone --depth 1 https://github.com/microsoft/Microsoft-Rocketbox` (insan hareket kayıtları, MIT)
3. Python 3.13 ortamında `pip install -r requirements.txt` (Blender, `bpy` paketi olarak gelir)
4. `python extract_mocap.py /yol/Microsoft-Rocketbox /yol/mocap` kayıtları okunabilir hale getirir
5. `export MAKEHUMAN=/yol/makehuman MOCAP=/yol/mocap`
6. `python char.py` karakteri kurar (gövde, yüz, kumaş simülasyonu, saç, ayakkabı; yaklaşık 2 dakika)
7. `python glb.py ../../assets/character` model ve animasyon dosyalarını yazar

| Dosya | Görevi |
| --- | --- |
| `body.py` | Vücut ve yüz oranları (MakeHuman hedefleri, göz ve çene stilizasyonu) |
| `char.py` | Renkler, tişört, şort, logo, ayakkabı, saat; yüz ifadeleri; ortam gölgesi |
| `cloth.py` | Tişört ve şortun kıvrımları: bekleme pozunda kumaş simülasyonu |
| `hair.py` | Saç kümeleri, sakal ve kaş telleri |
| `rig.py`, `rig2.py` | İskelet ve ters kinematik (eklem yönleri, el ve ayak hedefleri) |
| `mocap.py` | Hareket kaydını karakterin iskeletine aktarır |
| `clips.py` | Animasyonlar: `fn(u)` 0..1 zamanında pozu, yüz ifadesini ve bakışı döndürür |
| `glb.py` | glTF yazıcı |

## Yeni hareket eklemek

1. `clips.py` içinde hareketi yazıp `CLIPS` sözlüğüne, dosya adını `glb.py` içindeki `FN` sözlüğüne ekle.
2. `glb.py` çalıştır: modele dokunulmaz, 60-140 KB'lık yeni bir animasyon dosyası oluşur.
3. Uygulamada `src/components/fitness-character/types.ts` ve `registry.ts` dosyalarına kaydı ekle, poster görselini
   `assets/character/posters/` altına koy.

Modelde doku (texture) dosyası yoktur: renkler köşe rengi, logolar geometridir. React Native'de GLB içine gömülü
dokular sorun çıkardığı için bilinçli bir tercihtir.
