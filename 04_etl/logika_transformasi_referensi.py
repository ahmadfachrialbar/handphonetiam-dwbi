import pandas as pd,html,re,sqlite3,csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.chart import BarChart,Reference
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as BAD
BASE=Path(__file__).resolve().parent.parent
raw=pd.read_csv(BASE/'02_data'/'utama'/'Dataset tokopedia-product-reviews-2019.csv')
d=raw[raw.shop_id==113813].copy().reset_index(drop=True)
d['text']=d.text.map(lambda s:BAD.sub('',html.unescape(s)));d['product_name']=d.product_name.map(html.unescape)
# kamus
alay={}
for r in csv.DictReader(open(BASE/'02_data'/'pendukung'/'alay.csv',encoding='utf-8',errors='replace')): alay.setdefault(r['slang'],r['formal'])
for r in csv.DictReader(open(BASE/'04_etl'/'alay_override.csv',encoding='utf-8')): alay[r['slang']]=r['formal']
lex={}
for f in [BASE/'02_data'/'pendukung'/'positive.tsv',BASE/'02_data'/'pendukung'/'negative.tsv']:
    for l in open(f,encoding='utf-8').read().splitlines()[1:]:
        w,s=l.split('\t');lex[w.strip()]=int(s)
for r in csv.DictReader(open(BASE/'04_etl'/'lexicon_override.csv',encoding='utf-8')):
    lex[r['word']]=int(r['score'])
def norm(t):
    return ' '.join(alay.get(w,w) for w in re.findall(r'[a-z]+',t.lower()))
d['bersih']=d.text.map(norm)
d['skor']=d.bersih.map(lambda t:round(sum(lex.get(w,0) for w in t.split()),1))
J=[('Rusak / tidak berfungsi',r'(?<!tidak )(?<!tidak ada )(?<!tidak ada yang )(?<!tidak cepat )\b(rusak|cacat|mati|putus)\b|\btidak (bisa|berfungsi|nyala|menyala)\b'),
('Tidak sesuai / salah kirim',r'tidak sesuai|salah (kirim|warna|barang|ukuran)|\bbeda\b|tidak lengkap'),
('Kualitas rendah',r'(?<!tidak )(?<!tidak ada )\b(jelek|buruk|mengecewakan|kecewa|tipis)\b|\bkurang (bagus|mantap|kuat|baik)\b'),
('Pengiriman lambat',r'(?<!tidak )\b(lambat|telat)\b|(?<!tidak )(?<!tahan )(?<!belum )\blama\b'),
('Layanan penjual',r'(respon|respons).{0,10}(lama|lambat|kurang)|tidak ada (konfirmasi|info)|tidak (dibalas|direspon)|(?<!tidak )(kurang|tidak) ramah'),
('Kemasan buruk',r'(packing|kemasan).{0,15}(kurang|jelek|parah|rusak)|(?<!tidak )(?<!tidak ada )(?<!tidak sampai )\b(penyok|pecah|hancur)\b')]
F=['f_rusak','f_tidak_sesuai','f_kualitas','f_lambat','f_layanan','f_kemasan']
for c,(n,p) in zip(F,J): d[c]=d.bersih.str.contains(p,regex=True).astype(int)
S=[('Vape',r'vape|vapor|coil|atomix|druga|avocado|dekstop awt'),
('Audio',r'headset|headshet|headseat|handsfree|heandsfree|earphone|headphone|speaker|\bmic\b|microphone|audio|sound card|mp3'),
('Powerbank',r'power ?bank'),
('Holder & Tripod HP',r'holder|tripod|tongsis|car stent|bracket|perekat'),
('Kabel & Charger',r'kabel|cable|charger|adapt|saver|hub|otg|converter|colokan'),
('Komputer, Kamera & Gaming',r'mouse|keyboard|memory|card reader|kamera|camera|dvr|gamepad|game|controller|pubg|proyektor|cooler|vr box|lcd (writing|drawing)|writing tablet'),
('Lampu & Senter',r'lampu|senter|bohlam|headlamp|lilin|laser'),
('Kecantikan & Kesehatan',r'rambut|cukur|hair|catok|kuas|brush|kuku|manicure|lip|masker|eyebrow|gigi|deker|dekker|kacamata|koyo|ngorok|kaos kaki|posture|punggung|kerik|aloe'),
('Perkakas & Otomotif',r'obeng|kunci sok|sock|glue|lem tembak|gergaji|tang |tweezers|simoniz|spidol ban|kanebo|lap |organizer|humidifier'),
('Rumah Tangga & Lainnya','')]
def sub(n):
    s=n.lower()
    if re.search(r'card reader|memory|converter hdmi|hdmi to',s): return 'Komputer, Kamera & Gaming'
    if re.search(r'alat cukur|klip ziplock',s): return 'Rumah Tangga & Lainnya' if 'klip' in s else 'Kecantikan & Kesehatan'
    if 'gamepad' in s: return 'Komputer, Kamera & Gaming'
    if 'bohlam led speaker' in s: return 'Lampu & Senter'
    for k,p in S:
        if re.search(p,s): return k
d['subkategori']=d.product_name.map(sub)
def sold(s):
    if pd.isna(s) or s=='broken': return None
    s=s.replace(',','.'); return int(round(float(s[:-2])*1000)) if s.endswith('rb') else int(s)
d['terjual']=d.sold.map(sold)
P=d.groupby('product_id').agg(nama=('product_name','first'),sub=('subkategori','first'),terjual=('terjual','max'),n=('rating','size'),r=('rating','mean'),k=('rating',lambda x:(x<=3).sum())).reset_index().sort_values(['k','n'],ascending=False)

wb=Workbook()
H=PatternFill('solid',fgColor='1F4E78');T=Side(style='thin',color='BFBFBF');B=Border(T,T,T,T)
def sheet(n,w):
    s=wb.create_sheet(n)
    for i,x in enumerate(w): s.column_dimensions[chr(65+i)].width=x
    s.sheet_view.showGridLines=False
    s.page_setup.orientation='landscape';s.page_setup.fitToHeight=0;s.sheet_properties.pageSetUpPr.fitToPage=True
    return s
def put(s,r,vals,head=False,fmt=None,wrap=True):
    for i,v in enumerate(vals,1):
        c=s.cell(r,i,v);c.font=Font(name='Arial',size=10,bold=head,color='FFFFFF' if head else '000000')
        c.alignment=Alignment(wrap_text=wrap,vertical='top');c.border=B
        if head:c.fill=H
        if fmt and i in fmt:c.number_format=fmt[i]
def title(s,r,t):
    s.cell(r,1,t).font=Font(name='Arial',bold=True,size=13,color='1F4E78')
def table(s,r,t,head,rows,fmt=None):
    title(s,r,t);put(s,r+1,head,True)
    for i,x in enumerate(rows): put(s,r+2+i,x,fmt=fmt)
    return r+len(rows)+4
N=len(d)+1;M=len(P)+1
rng=lambda c:f'Data_Ulasan!${c}$2:${c}${N}'
pr=lambda c:f'Produk!${c}$2:${c}${M}'
wb.remove(wb.active)
s=sheet('Ringkasan',[24,95])
r=table(s,1,'Informasi Dataset',['Hal','Isi'],[
['File sumber','Dataset_tokopedia-product-reviews-2019.csv'],
['Isi asli',f'{len(raw):,} ulasan, {raw.shop_id.nunique()} toko, {raw.product_id.nunique():,} produk, 5 kategori, 8 kolom'.replace(',','.')],
['Toko dipilih','handphonetiam (shop_id 113813)'],
['Cakupan',f'{len(d)} ulasan dan {len(P)} produk milik toko ini. Kategori asli di dataset: handphone; isi produk beragam (audio, kabel, vape, dll.)'],
['Alasan pilih toko','Porsi ulasan bintang 1-3 paling tinggi di antara lima toko dengan ulasan terbanyak (16,2%)'],
['Domain','Retail & E-commerce'],
['User (satu)','Pemilik toko handphonetiam, sebagai pengambil keputusan tertinggi (asumsi; dataset tidak memuat struktur organisasi)'],
['Masalah','Pemilik toko belum memiliki gambaran terukur mengenai kepuasan pelanggan, produk yang paling banyak dikeluhkan, dan penyebab keluhan, sehingga sulit menentukan prioritas perbaikan.'],
['Keterbatasan','Tidak ada tanggal, harga, dan data pembeli: tren, omzet, pembelian ulang, dan churn tidak dapat dihitung. Star schema tanpa dimensi waktu diperbolehkan.']])
table(s,r,'Pertanyaan Pemilik Toko',['Pertanyaan','Jawaban di dashboard'],[
['Apakah pelanggan puas dan target tercapai?','Kartu KPI berstatus Tercapai / Tidak Tercapai'],
['Produk mana yang mengecewakan?','Peringkat produk berdasarkan jumlah ulasan keluhan'],
['Kecewa karena apa?','Grafik jenis keluhan'],
['Adakah bintang tinggi tetapi isinya mengeluh?','Daftar keluhan tersembunyi'],
['Mana yang dibenahi dulu?','Produk dengan keluhan banyak dan unit terjual tinggi']])
s=sheet('Objective_BSC_KPI',[10,42,52,14,12,18])
r=table(s,1,'Objective dan Balanced Scorecard',['Unsur','Isi'],[['Perspektif','Pelanggan (Customer)'],['Objective','Meningkatkan kepuasan pelanggan dan menurunkan keluhan pada toko handphonetiam'],['Ukuran hasil','Rating, proporsi ulasan puas dan keluhan, sebaran kepuasan antarproduk']])
s.merge_cells('B3:F3');s.merge_cells('B4:F4');s.merge_cells('B5:F5')
R=rng
kp=[['KPI-1','Rata-rata rating',f'=AVERAGE({R("E")})',4.5,'≥','0.00'],
['KPI-2','Persentase ulasan puas (bintang 4-5)',f'=COUNTIF({R("E")},">=4")/COUNT({R("E")})',0.90,'≥','0.0%'],
['KPI-3','Persentase ulasan parah (bintang 1-2)',f'=COUNTIF({R("E")},"<=2")/COUNT({R("E")})',0.05,'≤','0.0%'],
['KPI-4','Persentase produk (min. 20 ulasan) dengan rating ≥ 4,5',f'=COUNTIFS({pr("E")},">=20",{pr("F")},">=4.5")/COUNTIF({pr("E")},">=20")',0.70,'≥','0.0%'],
['KPI-5','Persentase unit terjual dari produk dengan rating ≥ 4,5',f'=SUMIF({pr("F")},">=4.5",{pr("D")})/SUM({pr("D")})',0.60,'≥','0.0%']]
title(s,r,'Key Performance Indicator');put(s,r+1,['Kode','KPI','Nilai saat ini','Target (usulan)','Arah','Status'],True)
for i,k in enumerate(kp):
    n=r+2+i
    op='>=' if k[4]=='≥' else '<='
    put(s,n,[k[0],k[1],k[2],k[3],k[4],f'=IF(C{n}{op}D{n},"Tercapai","Tidak Tercapai")'],fmt={3:k[5],4:k[5]})
put(s,r+8,['Catatan','Target adalah usulan tim, bisa diubah di kolom D. KPI-4 dan KPI-5 memakai sheet Produk.'])
s.merge_cells(f'B{r+8}:F{r+8}')
s=sheet('Sumber_Data',[24,48,52,45])
r=table(s,1,'Sumber Data',['Sumber','Isi','Peran','Asal'],[
['Utama: ulasan Tokopedia 2019',f'{len(raw)} baris, 8 kolom','Fakta ulasan dan dimensi produk','Hugging Face: https://huggingface.co/datasets/farhamu/tokopedia-product-reviews-2019'],
['Pendukung: InSet',f'{len(lex)} entri kata/frasa berbobot -5 s.d. 5','Skor sentimen per ulasan (dipakai per kata tunggal)','https://github.com/fajri91/InSet'],
['Pendukung: Kamus Alay',f'{len(alay)} pemetaan kata gaul ke baku','Normalisasi teks saat ETL','https://github.com/nasalsabila/kamus-alay'],
['Pendukung: subkategori',f'{P["sub"].nunique()} subkategori untuk {len(P)} produk','Dimensi subkategori','Dibuat sendiri dengan aturan kata kunci (bantuan AI); wajib dicek manual']])
desc={'text':'Isi ulasan','rating':'Bintang 1-5','category':'Kategori asli','product_name':'Nama produk','product_id':'ID produk','sold':'Unit terjual (teks, misal 1,2rb)','shop_id':'ID toko','product_url':'Tautan produk'}
r=table(s,r,'Kamus Kolom Data Utama',['Kolom','Arti','Nilai unik (semua data)','Kosong (semua data)'],[[c,desc[c],int(raw[c].nunique()),int(raw[c].isna().sum())] for c in raw.columns])
table(s,r,'Masalah Kualitas Data (toko terpilih)',['Masalah','Temuan','Penanganan di ETL'],[
['Kolom sold berupa teks',"Ada format 'rb' dan nilai 'broken' pada data penuh",'Konversi ke angka; nilai tidak valid menjadi NULL'],
['sold berulang per ulasan','Nilai milik produk, bukan per ulasan','Simpan di dim_produk, jangan dijumlah dari fakta'],
['Kode HTML','Contoh &#40; pada nama produk','Decode HTML'],
['Bahasa tidak baku dan emoji','ga, bgs, udh, dll.','Huruf kecil, buang simbol, normalisasi kamus'],
['Teks berulang',f'{int(d.text.duplicated().sum())} teks sama dengan ulasan lain','Dipertahankan: ulasan pendek wajar berulang'],
['Rating tidak selalu cocok dengan teks','Ada bintang 1-3 dengan teks pujian atau kosong makna','Catat sebagai noise untuk data mining']])
s=sheet('EDA',[46,16,16,18,16])
title(s,1,'Distribusi Rating');put(s,2,['Rating','Jumlah ulasan','Persentase','Rata-rata skor InSet','Rata-rata panjang (huruf)'],True)
for i in range(5):
    n=3+i
    put(s,n,[i+1,f'=COUNTIF({R("E")},A{n})',f'=B{n}/SUM($B$3:$B$7)',f'=IFERROR(AVERAGEIF({R("E")},A{n},{R("H")}),0)',f'=IFERROR(AVERAGEIF({R("E")},A{n},{R("O")}),0)'],fmt={3:'0.0%',4:'0.00',5:'0'})
def chart(t,a,b,c,anchor,bar='col'):
    ch=BarChart();ch.type=bar;ch.title=t;ch.add_data(Reference(s,min_col=2,min_row=a,max_row=b),titles_from_data=True)
    ch.set_categories(Reference(s,min_col=c,min_row=a+1,max_row=b));ch.legend=None;ch.roundedCorners=False;ch.title.overlay=False
    ch.x_axis.delete=False;ch.y_axis.delete=False;ch.width=18;ch.height=7;s.add_chart(ch,anchor)
chart('Jumlah ulasan per rating',2,7,1,'G1')
title(s,10,'Jenis Keluhan (satu ulasan bisa lebih dari satu)');put(s,11,['Jenis','Pada bintang 1-3','% dari bintang 1-3','Pada bintang 4-5 (tersembunyi)'],True)
for i,(nm,_) in enumerate(J):
    n=12+i;col='IJKLMN'[i]
    put(s,n,[nm,f'=COUNTIFS({R(col)},1,{R("E")},"<=3")',f'=B{n}/COUNTIF({R("E")},"<=3")',f'=COUNTIFS({R(col)},1,{R("E")},">=4")'],fmt={3:'0.0%'})
chart('Jenis keluhan pada bintang 1-3',11,17,1,'G16','bar')
title(s,20,'Per Subkategori');put(s,21,['Subkategori','Ulasan','Rata-rata rating','Keluhan (1-3)','% keluhan'],True)
subs=d.subkategori.value_counts().index
for i,k in enumerate(subs):
    n=22+i
    put(s,n,[k,f'=COUNTIF({R("D")},A{n})',f'=AVERAGEIF({R("D")},A{n},{R("E")})',f'=COUNTIFS({R("D")},A{n},{R("E")},"<=3")',f'=D{n}/B{n}'],fmt={3:'0.00',5:'0.0%'})
r=24+len(subs)
title(s,r,'10 Produk dengan Keluhan Terbanyak');put(s,r+1,['Produk','Ulasan','Rata-rata rating','Keluhan (1-3)','% keluhan'],True)
for i in range(10):
    n=r+2+i;q=i+2
    put(s,n,[f'=Produk!B{q}',f'=Produk!E{q}',f'=Produk!F{q}',f'=Produk!G{q}',f'=D{n}/B{n}'],fmt={3:'0.00',5:'0.0%'})
r+=14
low=d[d.rating<=3];hit=int((low[F].sum(axis=1)>0).sum())
table(s,r,'Temuan Awal dan Keterbatasan Metode',['Temuan'],[
[f'Data tidak seimbang: {len(low)} keluhan dari {len(d)} ulasan. Model klasifikasi perlu class weight/oversampling; nilai dengan F1 dan recall, bukan akurasi saja.'],
[f'Kata kunci mengenali jenis keluhan pada {hit} dari {len(low)} ulasan bintang 1-3; sisanya tidak terklasifikasi.'],
['Jenis keluhan dan skor InSet bersifat pendekatan: negasi dan sindiran bisa salah. Cek sampel manual sebelum dipakai di laporan.'],
['Keluhan tersembunyi (bintang 4-5) perlu dibaca ulang karena kata kunci bisa muncul dalam kalimat positif.']])
s=sheet('Star_Schema',[22,28,18,62])
r=table(s,1,'Diagram (grain: 1 baris fakta = 1 ulasan)',['Dimensi','Relasi ke fact_ulasan','Kardinalitas'],[['dim_produk','produk_key','1 : N'],['dim_subkategori','subkategori_key','1 : N'],['dim_toko','toko_key','1 : N'],['dim_rating','rating_key','1 : N']])
r=table(s,r,'Tabel dan Kolom',['Tabel','Kolom','Jenis','Sumber / aturan'],[
['dim_toko','toko_key','PK','Surrogate key'],['dim_toko','shop_id, nama_toko','Atribut','CSV; nama dari product_url'],
['dim_produk','produk_key','PK','Surrogate key'],['dim_produk','product_id, nama_produk, url','Atribut','CSV, decode HTML'],['dim_produk','unit_terjual','Atribut numerik','CSV sold, dikonversi'],
['dim_subkategori','subkategori_key','PK','Surrogate key'],['dim_subkategori','nama_subkategori','Atribut','Sheet Produk (buatan sendiri)'],
['dim_rating','rating_key','PK','1-5'],['dim_rating','rating, label_kepuasan, tingkat','Atribut','4-5 Puas; 3 Keluhan ringan; 1-2 Keluhan parah'],
['fact_ulasan','ulasan_key','PK','Nomor urut'],['fact_ulasan','produk_key, subkategori_key, toko_key, rating_key','FK','Lookup ke dimensi'],['fact_ulasan','teks_ulasan','Degenerate','Dipakai data mining']])
table(s,r,'Measures di fact_ulasan',['Measure','Rumus / isi','Agregasi','Dipakai untuk'],[
['jumlah_ulasan','1','SUM','Semua persentase'],['nilai_rating','1-5','AVG','KPI-1, KPI-4'],['flag_puas','rating >= 4','SUM','KPI-2'],['flag_parah','rating <= 2','SUM','KPI-3'],['flag_keluhan','rating <= 3','SUM','Label data mining'],['skor_inset','Jumlah bobot kata','AVG','Analisis sentimen'],['f_rusak ... f_kemasan','0/1 dari kata kunci','SUM','Jenis keluhan'],['dim_produk.unit_terjual','Level produk','SUM dari dimensi','KPI-5']])
ddl=open(BASE/'03_rancangan'/'ddl_dw.sql',encoding='utf-8').read()
s=sheet('DDL',[90])
title(s,1,'DDL (sintaks MySQL 8.0). Salin kolom A baris 3 ke bawah.')
for i,l in enumerate(ddl.split('\n')):
    c=s.cell(3+i,1,l or None);c.font=Font(name='Courier New',size=10)
s=sheet('Produk',[14,75,28,14,10,10,12])
put(s,1,['product_id','Nama produk','Subkategori','Unit terjual','Ulasan','Rating','Keluhan 1-3'],True)
for i,x in enumerate(P.itertuples()):
    n=i+2
    put(s,n,[int(x.product_id),x.nama,x.sub,None if pd.isna(x.terjual) else int(x.terjual),f'=COUNTIF({R("B")},A{n})',f'=AVERAGEIF({R("B")},A{n},{R("E")})',f'=COUNTIFS({R("B")},A{n},{R("E")},"<=3")'],fmt={1:'0',4:'#,##0',6:'0.00'},wrap=False)
s=sheet('Data_Ulasan',[7,14,45,26,8,70,50,10,9,12,10,9,9,10,9])
put(s,1,['No','product_id','Nama produk','Subkategori','Rating','Teks ulasan','Teks bersih','Skor InSet']+F+['Panjang'],True)
for i,x in enumerate(d.itertuples()):
    v=[i+1,int(x.product_id),x.product_name,x.subkategori,int(x.rating),x.text,x.bersih,x.skor]+[int(getattr(x,c)) for c in F]+[len(x.text)]
    put(s,i+2,v,fmt={2:'0'},wrap=False)
    for k in (3,6,7): s.cell(i+2,k).data_type='s'
for n in ['Produk','Data_Ulasan']:
    wb[n].freeze_panes='A2';wb[n].auto_filter.ref=wb[n].dimensions
wb.save(BASE/'03_rancangan'/'DWBI_handphonetiam.xlsx')
print(len(lex),len(alay),hit,len(low));print(d.groupby('rating').skor.mean());print(d.subkategori.value_counts())
for k,g in P.groupby('sub'): print(k,':',' | '.join(x[:28] for x in g.nama))
