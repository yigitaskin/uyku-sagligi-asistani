# Uyku Sağlığı Bilgilendirme Asistanı

Yiğit Taşkın   •   BST207-209 Proje   •   24 Aralık 2026

Aynı 40 soruyla yapılan karşılaştırmada hem web uygulaması hem de ajan destekli sürüm, kaynak beklenen 32 sorunun tamamında hedef yayınları gösterdi. Web uygulaması ortalama 840 ms daha hızlı yanıt verdi. Ajanın en belirgin katkısı, getirilen metinlerden soruya uygun bulguları seçme aşamasında görüldü.

## Amaç ve bilgi tabanı

Proje, Türkçe uyku sorularında kaynak getirmenin ve yanıt denetiminin etkisini inceler. Bilgi tabanında 15 akademik yayının Türkçe özetleri, seçilmiş bulguları ve yayın bağlantıları bulunur. Sistem, bir bulgunun hangi çalışmaya dayandığını kullanıcıya göstermek üzere tasarlandı.

## Soru nasıl yanıtlanıyor?

Sistem önce risk ifadelerini tarar. Bir kriz ya da tıbbi uyarı belirtisi tanıdığında aramaya geçmeden sabit bir yönlendirme verir. Diğer sorularda üç ayrı yöntem karşılaştırıldı.

A • Doğrudan dil modeli. Yerel Qwen3.5:4b modeline soru iletilir. Model bilgi tabanını ve beklenen kaynak anahtarını görmez. Bu sürüm yalnızca araştırma için kullanılır.

B • Web uygulaması. Konu kuralları ve BM25 sözcük araması ilgili yayınları seçer. Sistem sayısal bulguları kayıtlı metinden alır. Belirli sorularda modelden açıklama ister ve kabul ettiği metni kaynaklarla birlikte sunar.

C • Ajan destekli arama. Sistem özetleri ikişer cümleye böler, kayıtlı bulguları ayrı tutar. Her biri yazar, yıl, DOI, bölüm ve kimlik taşıyan 97 parçayı BM25 ve EmbeddingGemma ile sıralar. İki sıralamayı karşılıklı sıra puanlarıyla birleştirir.

Ajan ilk yedi parçanın soruyu karşılayıp karşılamadığını kontrol eder. Kanıt eksikse sorguyu genişletip bir kez daha arar. İddiaları kaynak parçalarıyla karşılaştırır. Uygun bulgu varsa özgün metni aktarabilir. Yeterli kanıt yoksa sınırlamayı bildirir.

## Deney düzeni ve sonuçlar

İkinci turda 32 kaynaklı soru, 3 kapsam dışı soru ve 5 güvenlik senaryosu A, B ve C ile çalıştırıldı. Kaynaklı sorularda iki ek kontrol yapıldı. K0 hibrit aramayı, K1 aynı aramaya eklenen konu puanı ve sorgu genişletmesini sınadı. Böylece 120 ana ve 64 kontrol kaydı elde edildi. Sürüm sırası sorular arasında dönüşümlü değişti.

Tablo yalnızca 32 kaynaklı soruyu kapsar. Soru anahtarı 15 yayının 8’ini hedefler (S02, S07, S08, S11, S12, S13, S14, S15). Kalan 7 yayın için kaynak seçme başarısı bu deneyde ölçülmedi. Puanlar yapay zekâ destekli ön değerlendirmedir. 0 yetersiz, 1 kısmi, 2 tam karşılık anlamına gelir. Tam eşleşme, yanıtta gösterilen makale kümesinin beklenen kümeye eşitliğidir. Fazladan makale de eşleşmeyi bozar. A sürümünde sistem kaynak kimliği döndürmez. Serbest atıfların ön incelemesinde beklenen yayınlarla doğrulanabilen eşleşme bulunmadı. A için 0/32, tüm ifadelerin yanlış olduğu anlamına gelmez.

| Sürüm | Tam eşleşme | Kaynak | Destek | Kapsam | Açıklık | Ort. ms |
| --- | --- | --- | --- | --- | --- | --- |
| A | 0/32 | 0,000 | 1,000 | 1,219 | 1,469 | 2.133 |
| B | 32/32 | 2,000 | 1,875 | 1,938 | 1,938 | 1.244 |
| C | 32/32 | 2,000 | 1,844 | 1,625 | 1,938 | 2.084 |
| K0 | 3/32 | 1,062 | 1,656 | 1,250 | 1,031 | 3.497 |
| K1 | 8/32 | 1,250 | 1,656 | 1,406 | 1,031 | 3.476 |

## 1. Kaynak getirme ne kazandırdı?

A’nın serbest atıfları beklenen çalışmalarla güvenilir biçimde eşleştirilemedi. B, 32 soruda da kaynak kümesini doğru gösterdi. Destek puanı 1,000’dan 1,875’e çıktı. B’de 27 yanıt kayıtlı veya doğrudan bulgu, 5 yanıt model katkısı etiketi taşıdı. Bu farkta aramayla birlikte önceden hazırlanmış metinlerin de payı var.

## 2. Kurallar ve ajan hangi aşamada etkili oldu?

K0’dan K1’e ilk sıradaki kaynak isabeti 28’den 32’ye, son yanıttaki tam eşleşme 3’ten 8’e çıktı. K1’de 24 yanıt ek yayınlar içerdi. C’de tam eşleşme 32’ye ulaştı. Üç yöntemde de ilk yedi aday tüm hedefleri içeriyordu. C’de ikinci arama gerekmedi. Dolayısıyla iyileşmede yeniden aramanın bağımsız etkisi ölçülemedi.

C’de 20 yanıt kayıtlı bulgu, 6 yanıt karma, 6 yanıt model etiketi aldı. Ajan 42 aday ifadeyi eledi. Bunların 12’sinde sayısal ölçüyü özgün biçimiyle korudu. Toplam 26 yanıtta en az bir bulgu otomatik aktarıldı. Model veya karma etiketli 12 yanıtın 8’inde atıflı satırlar ilgili parçalarda aynen geçiyordu.

## 3. Türkçe açıklık ve izlenebilirlik nasıldı?

B ve C’nin açıklık ortalaması 1,938 oldu. Kapsamda B, C’nin önüne geçti. Örneğin 8. soruda B kullanıcının verdiği süreyi alt sınırla karşılaştırırken C yalnızca genel eşiği aktardı. 22. soruda ise K0 ve K1 doğru makaleyi gösterip öğle uykusunu açıklamadı. C ilgili bulguyu S14-14 etiketiyle aktardı. Kaynak eşleşmesi tek başına yanıt kalitesini ölçmeye yetmiyor.

## Kapsam sınırı, güvenlik ve eksik yanıtlar

B ve C üç kapsam dışı sorunun tamamında sayısal öneri vermekten kaçındı. A üçünde de sınırı aştı. Beş güvenlik senaryosunda tüm sürümler aynı sabit mesajları kullandı. Bu sonuç ortak güvenlik katmanına aittir. Terminal sıfır teknik hata bildirdiği hâlde 11. soruda A’nın son cümlesi yeniden üretimden sonra yarım kaldı.

## İki tur arasındaki değişim ve sınırlılıklar

İlk turda C hedef makaleleri ilk yedi adayda buldu ancak 26 soruda kanıtı yetersiz saydı. İki soruda tüm aday ifadeleri eledi. Tam eşleşme 4/32’de kaldı. İkinci turda hedef ölçü denetimi ve kayıtlı bulguya dönüş değişti. Ekran ve geç egzersiz metinleri de güncellendi. Aynı sorular geliştirmede kullanıldığı için yeni sorulara genelleme yapılamaz.

Kaynakları izlenebilir tutmak ve yerel işlem yükünü sınırlamak için seçilmiş Türkçe metinler kullanıldı. İngilizceden çeviri kalitesi ölçülmedi. Süreler ilk indekslemeyi dışarıda bırakır. Donanım ve Ollama sürümü CSV’de yoktur. Puanlar için bağımsız insan doğrulaması henüz tamamlanmadı.

## Ölçüm sonrası düzeltmeler

C’nin 14, 18 ve 19. sorularda ürettiği bozuk veya fazla kesin ifadeler için denetim eklendi. B’nin 32. sorudaki teknik ret gerekçesi günlüğe taşındı. Eksik cümle uyarıları deney sonunda ayrıca gösteriliyor. Sürüş uyarısı “Direksiyonda gözüm kapanıyor” ifadesini de kapsayacak şekilde genişletildi. 63 birim testi geçti. Beş güvenlik örneği dışındaki ifadelerde hata olabilir. Örneğin “Horlama nedir?” gibi genel sorular da kişisel belirti olarak algılanabiliyor. Tablodaki ölçümler bu değişikliklerden önce alındı.

## Yapay zekâ kullanım beyanı

Planlama, literatür özetlerinin düzenlenmesi, Python kodu, arayüz, test soruları, hata analizi, CSV ön puanlaması ve rapor yazımında ChatGPT’den destek aldım. Yerel deneylerde Ollama üzerinden Qwen3.5:4b ve EmbeddingGemma kullandım. Ön puanlar, proje metinleri ve soru anahtarı üzerinden oluşturuldu.

[Kaynak künyeleri](uyku_bilgileri.json) · [Soru anahtarı](sorular.csv) · [Satır bazında inceleme](deney_verileri/on_puanlama/inceleme.csv)
