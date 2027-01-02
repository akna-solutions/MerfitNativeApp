# MBFit karakteri: üretim hattı

Uygulamadaki `assets/character/**/*.glb` dosyaları bu klasörden üretilir; elle düzenlenmez. Aynı kaynak üç çıktı verir:
yüksek kaliteli render (Blender Cycles), uygulama modeli (GLB) ve Mixamo/Blender paketi (FBX + .blend).

## Gerekenler

| Kaynak | Lisans | Ortam değişkeni |
| --- | --- | --- |
| [makehuman](https://github.com/makehumancommunity/makehuman) deposu: gövde ağı ve şekil hedefleri | CC0 | `MAKEHUMAN` |
| MakeHuman sistem varlıkları (`CC0/legacy-mh_system_CC0.zip`, Makehuman-2/MH2_Asset_Repository_CCO sürümleri): ten ve göz dokusu | CC0 | `MAKEHUMAN_ASSETS` |
| [Microsoft-Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox): insan hareket kayıtları | MIT | `MOCAP` (çıkarılmış hali) |
| npm `@fontsource/open-sans@5.1.0` paketi: logodaki "Fit" | OFL 1.1 | `OPEN_SANS` |

Python 3.13 ortamında `pip install -r requirements.txt` (Blender, `bpy` paketi olarak gelir). Logodaki "MB" harfleri
`assets/brand` içindeki marka dosyasından okunur. Ara dosyalar `/tmp` altına yazılır.

## Adımlar

```
python extract_mocap.py /yol/Microsoft-Rocketbox /yol/mocap   # bir kez
python stage1.py                                              # gövde + tişört/şort kumaş simülasyonu
python sheet.py 1440 1800 32 yuz on yan arka ucceyrek basparmak bekleme   # render (SOUT: çıktı klasörü)
TEX=2048 python mobile.py /tmp/mtex                           # seyreltilmiş model + dokular
python dress.py                                               # kıyafet ağırlıkları, kumaş altındaki teni atma
EMBED=1 python glb3.py ../../assets/character /tmp/mtex       # uygulama modeli + sosyal animasyonlar
EX=1 python glb3.py ../../assets/character /tmp/mtex          # egzersiz animasyonları (ekipmanlı)
python mixamo.py /tmp/mtex /tmp/mix                           # FBX, GLB ve .blend (mixamorig kemik adları)
```

| Dosya | Görevi |
| --- | --- |
| `base3.py`, `body.py` | Vücut ve yüz oranları, yüz ifadeleri |
| `stage1.py`, `cloth.py` | Giysi kalıbı ve kumaş simülasyonu |
| `cloth3.py`, `logo3.py` | Kumaş dokusu, dikişler, MBFit logosu |
| `skin3.py`, `eyes3.py`, `uvb.py` | Ten ve göz dokuları, UV üzerine pişirme |
| `hair3.py` | Saç, sakal, kaş ve kirpik telleri |
| `shoe3.py` | Spor ayakkabı |
| `asm.py`, `bl.py` | Parçaları birleştirir; Blender malzeme, ışık ve kamera yardımcıları |
| `rig.py`, `rig2.py`, `mocap.py`, `clips.py` | İskelet, hareket aktarımı ve animasyonlar |
| `moves2.py`, `exercises.py` | Egzersiz pozları, tekrar temposu, kamera yönü |
| `props3.py` | Halter, dambıl, bench, kablo istasyonu gibi ekipmanlar |
| `dress.py` | Geniş açılı hareketlerde kıyafetten ten taşmasını önler |
| `mobile.py`, `glb3.py`, `mixamo.py`, `sheet.py` | Çıktılar |

## Yeni hareket eklemek

1. `clips.py` içinde hareketi yazıp `CLIPS` sözlüğüne, dosya adını `glb3.py` içindeki `FN` sözlüğüne ekle.
2. `EMBED=1 ONLY=<klip> python glb3.py ../../assets/character /tmp/mtex` çalıştır: 60-140 KB'lık yeni bir animasyon dosyası oluşur.
3. Uygulamada `src/components/fitness-character/types.ts` ve `registry.ts` dosyalarına kaydı ekle, poster görselini
   `assets/character/posters/` altına koy.

### Egzersiz

1. `moves2.py` içindeki `MV` sözlüğüne pozu (`f(s)`: s=0 başlangıç, s=1 hareketin diğer ucu), kamerayı, ekipmanı ve tempoyu ekle.
2. `EX=1 ONLY=<ad> python glb3.py ../../assets/character /tmp/mtex` çalıştır. Kadraj değerleri `/tmp/views.json` dosyasına yazılır.
3. `src/components/fitness-character/exercises.ts` dosyasına kaydı ekle. Anahtar, egzersizin katalogdaki adıdır
   (`Lat Pulldown` için `lat-pulldown`); katalogdaki ad farklıysa `ALIASES` listesine yaz.

## Dokular

Dokular GLB içine gömülüdür. Tarayıcıda GLTFLoader bunları kendisi açar; telefonda
`engine/nativeTextures.ts` önbelleğe yazıp expo-gl ile yükler. Bu yol her görselin `extras` alanında genişlik ve
yükseklik bekler, `glb3.py` bunu yazar.
