import type { LegalSection } from "./LegalDocument";

/** Destek ve KVKK basvurulari icin iletisim adresi (Yardim ekraniyla ayni). */
export const SUPPORT_EMAIL = "support@mbfit.app";

export const LEGAL_UPDATED_AT = "23 Aralık 2026";

export const PRIVACY_INTRO =
  "Bu politika, MB Fit mobil uygulamasını ve MB Shop mağazasını kullanırken hangi kişisel verilerini neden " +
  "işlediğimizi, kimlerle paylaştığımızı ve haklarını anlatır. Verilerin 6698 sayılı Kişisel Verilerin Korunması " +
  "Kanunu (KVKK) ve ilgili mevzuata uygun olarak işlenir.";

export const PRIVACY_SECTIONS: LegalSection[] = [
  {
    title: "Topladığımız bilgiler",
    paragraphs: [
      "Hesap bilgileri: ad, soyad, kullanıcı adı, e-posta adresi ve isteğe bağlı telefon numarası. Google veya Apple ile giriş yaparsan bu hizmetlerin bize verdiği kimlik ve e-posta bilgisi.",
      "Fitness ve sağlık bilgileri: yaş, cinsiyet, boy, kilo, hedef kilo, vücut ölçüleri, antrenman tercihleri, yaptığın antrenmanlar, öğünlerin, alerji ve beslenme tercihlerin. Bu bilgileri sen girersin.",
      "Adım bilgisi: izin verirsen telefonunun hareket sensöründen günlük adım sayın okunur ve günlük toplam olarak kaydedilir.",
      "Fotoğraflar: öğün eklerken çektiğin veya seçtiğin yemek fotoğrafları yalnızca yemeği tanımak için işlenir. Kamera ayrıca ürün barkodu okumak için kullanılır.",
      "MB Shop: teslimat adreslerin, siparişlerin, sepetin, favorilerin ve ürün yorumların.",
      "Cihaz bilgileri: bildirim gönderebilmek için cihazının bildirim anahtarı, cihaz türü ve uygulama sürümü.",
    ],
  },
  {
    title: "Bilgileri ne için kullanıyoruz",
    paragraphs: [
      "Hesabını oluşturmak ve güvenle giriş yapmanı sağlamak.",
      "Sana özel antrenman ve beslenme planı hazırlamak, kalori ve ilerleme hesaplamak.",
      "Siparişlerini almak, teslim etmek ve siparişlerinle ilgili seninle iletişim kurmak.",
      "İzin verdiğin bildirimleri göndermek ve e-posta doğrulama ile şifre sıfırlama kodlarını iletmek.",
      "Uygulamayı güvenli tutmak, kötüye kullanımı önlemek ve hataları gidermek.",
      "Bilgilerini reklam amacıyla kullanmayız ve satmayız.",
    ],
  },
  {
    title: "Paylaştığımız hizmet sağlayıcılar",
    paragraphs: [
      "Uygulama yalnızca hizmeti sunmak için gereken ölçüde şu sağlayıcılarla çalışır: giriş için Google ve Apple; yemek fotoğrafı analizi ve beslenme asistanı için yapay zeka sağlayıcıları (ör. Google Gemini); bildirimler için Expo ve Apple/Google bildirim servisleri; e-posta gönderimi için e-posta sağlayıcımız; verilerin saklanması için sunucu sağlayıcımız.",
      "Bu sağlayıcıların bir kısmı yurt dışında bulunabilir; aktarım KVKK'daki yurt dışına aktarım kurallarına uygun yapılır.",
      "Yasal bir zorunluluk olduğunda yetkili kurumlarla paylaşım yapılabilir.",
    ],
  },
  {
    title: "Herkese açık bilgiler",
    paragraphs: [
      "Liderlik tablosunda ve ürün yorumlarında kullanıcı adın görünebilir. Profil > Gizlilik bölümünden liderlik tablosunda adının görünmesini kapatabilirsin.",
    ],
  },
  {
    title: "Saklama süresi ve hesap silme",
    paragraphs: [
      "Bilgilerin hesabın açık olduğu sürece saklanır. Profil > Gizlilik > Hesabı sil adımlarıyla hesabını istediğin an uygulamadan silebilirsin.",
      "Hesabını sildiğinde ad, e-posta, telefon, kullanıcı adı, profil fotoğrafı, adresler, giriş bağlantıları ve cihaz kayıtları silinir; antrenman ve beslenme kayıtların kimliğinle ilişkisi kaldırılarak anonim hale getirilir. Sipariş kayıtları vergi ve ticaret mevzuatının gerektirdiği süre boyunca kimliğinle eşleştirilmeden tutulur.",
    ],
  },
  {
    title: "Hakların",
    paragraphs: [
      "KVKK'nın 11. maddesi uyarınca verilerinin işlenip işlenmediğini öğrenme, bilgi isteme, düzeltilmesini veya silinmesini isteme, işlemeye itiraz etme ve zararının giderilmesini talep etme hakların vardır.",
      `Başvuru ve sorularını ${SUPPORT_EMAIL} adresine iletebilirsin.`,
    ],
  },
  {
    title: "Çocuklar",
    paragraphs: ["MB Fit 13 yaşından küçükler için tasarlanmamıştır ve bu yaştaki kullanıcıların kayıt olmasına izin vermez."],
  },
  {
    title: "Değişiklikler",
    paragraphs: ["Bu politikayı güncellediğimizde son güncelleme tarihini değiştiririz; önemli değişiklikleri uygulama içinden duyururuz."],
  },
];

export const TERMS_INTRO =
  "MB Fit'i kullanarak bu şartları kabul etmiş olursun. Lütfen dikkatlice oku.";

export const TERMS_SECTIONS: LegalSection[] = [
  {
    title: "Hizmet",
    paragraphs: [
      "MB Fit; antrenman planı, beslenme takibi, adım sayar ve MB Shop mağazasını sunan bir fitness uygulamasıdır.",
    ],
  },
  {
    title: "Sağlık uyarısı",
    paragraphs: [
      "Uygulamadaki planlar, kalori hesapları ve yapay zeka önerileri genel bilgilendirme amaçlıdır; tıbbi tavsiye, teşhis veya tedavi yerine geçmez. Bir sağlık sorunun varsa veya yeni bir egzersiz ya da diyet programına başlamadan önce doktoruna danış.",
      "Yemek fotoğrafı analizi ve besin değerleri tahminidir; hatalı olabilir.",
    ],
  },
  {
    title: "Hesabın",
    paragraphs: [
      "Kayıt olurken doğru bilgi vermekten ve hesabının güvenliğinden sen sorumlusun. Hesabını istediğin an Profil > Gizlilik > Hesabı sil adımlarıyla silebilirsin.",
      "Başkalarını rahatsız eden, uygunsuz veya yanıltıcı içerik (kullanıcı adı, yorum, fotoğraf) paylaşmamalısın. Bu kurallara uymayan hesapları kısıtlayabilir veya kapatabiliriz.",
    ],
  },
  {
    title: "MB Shop siparişleri",
    paragraphs: [
      "Ürün, fiyat, teslimat ve iade koşulları sipariş sırasında gösterilir. Mesafeli satış ve tüketici mevzuatındaki hakların saklıdır.",
    ],
  },
  {
    title: "Sorumluluk",
    paragraphs: [
      "Hizmeti kesintisiz ve hatasız sunmak için çalışırız ama bunu garanti edemeyiz. Yasaların izin verdiği ölçüde uygulamanın kullanımından doğan dolaylı zararlardan sorumlu değiliz.",
    ],
  },
  {
    title: "İletişim",
    paragraphs: [`Soruların için: ${SUPPORT_EMAIL}`],
  },
];
