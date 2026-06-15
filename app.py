import joblib
import numpy as np
import os
import warnings
from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from sklearn.exceptions import InconsistentVersionWarning
from datetime import datetime

warnings.filterwarnings("ignore", category=InconsistentVersionWarning)

app = Flask(__name__, template_folder='templates')
app.secret_key = 'travelku_secret_key'

app.jinja_env.globals['enumerate'] = enumerate

app.config['MYSQL_HOST']     = 'localhost'
app.config['MYSQL_USER']     = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB']       = 'db_travelku'

UPLOAD_FOLDER_PAKET = os.path.join('static', 'img', 'paket')
UPLOAD_FOLDER_GALERI = os.path.join('static', 'img', 'galeri')
os.makedirs(UPLOAD_FOLDER_PAKET, exist_ok=True)
os.makedirs(UPLOAD_FOLDER_GALERI, exist_ok=True)

mysql = MySQL(app)

try:
    model    = joblib.load('model.joblib')
    scaler   = joblib.load('scaler.joblib')
    le_kota  = joblib.load('le_kota.joblib')
    ML_READY = True
except Exception as e:
    print(f"[WARN] Model ML tidak ditemukan: {e}")
    ML_READY = False

KOTA_LIST   = ['Bali', 'Bandung', 'Batu', 'Jogja']
MINAT_LIST  = ['minat_edukasi','minat_healing','minat_romantis','minat_sejarah',
               'minat_camping','minat_petualangan','minat_outdoor','minat_keluarga',
               'minat_anak','minat_fotografi','minat_hiburan','minat_budaya','minat_kuliner']
LABEL_MINAT = ['Edukasi','Healing','Romantis','Sejarah','Camping','Petualangan',
               'Outdoor','Keluarga','Anak-anak','Fotografi','Hiburan','Budaya','Kuliner']

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'login' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def get_profil():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM profil_perusahaan LIMIT 1")
    row = cur.fetchone()
    cur.close()
    if row:
        return {'nama': row[1], 'email': row[2], 'telepon': row[3], 'alamat': row[4], 'deskripsi': row[5]}
    return {'nama': 'TravelKu', 'email': '', 'telepon': '', 'alamat': '', 'deskripsi': ''}

def update_paket_rating(id_paket):
    cur = mysql.connection.cursor()
    cur.execute("SELECT AVG(rating) FROM review WHERE id_paket = %s", (id_paket,))
    res = cur.fetchone()
    avg_rating = round(float(res[0]), 1) if res[0] is not None else 4.5
    cur.execute("UPDATE paket_wisata SET rating = %s WHERE id_paket = %s", (avg_rating, id_paket))
    mysql.connection.commit()
    cur.close()

# ── HELPER: bangun string fasilitas & itinerary dari form ──────────────
def build_fasilitas(form):
    """Ambil list fasilitas[] dari form, gabung jadi string 'A, B, C'."""
    items = form.getlist('fasilitas[]')
    items = [f.strip() for f in items if f.strip()]
    return ', '.join(items) if items else None

def build_itinerary(form):
    """
    Ambil jam_mulai[], jam_selesai[], hari[], dan kegiatan[] dari form.
    Format simpan: "HH:MM-HH:MM~N~Kegiatan||HH:MM-HH:MM~N~Kegiatan||..."
    """
    jam_mulais   = form.getlist('jam_mulai[]')
    jam_selesais = form.getlist('jam_selesai[]')
    haris        = form.getlist('hari[]')
    kegiatan     = form.getlist('kegiatan[]')

    rows = []
    for i, k in enumerate(kegiatan):
        k  = k.strip()
        jm = jam_mulais[i].strip()   if i < len(jam_mulais)   else ''
        js = jam_selesais[i].strip() if i < len(jam_selesais) else ''
        h  = haris[i].strip()        if i < len(haris)        else ''

        if not k and not jm and not js:
            continue

        jam_str = f"{jm}-{js}" if js else jm
        rows.append(f"{jam_str}~{h}~{k}")

    return '||'.join(rows) if rows else None
# ───────────────────────────────────────────────────────────────────────

@app.context_processor
def inject_riwayat_pelanggan():
    riwayat_pesanan = []
    if 'publik_login' in session:
        id_pelanggan = session['id_pelanggan']
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT pw.id_paket, pw.nama_paket, p.tgl_berangkat, p.jumlah_orang
            FROM pesanan p
            JOIN paket_wisata pw ON p.id_paket = pw.id_paket
            WHERE p.id_pelanggan = %s AND p.status = 'paid'
            ORDER BY p.tgl_berangkat DESC
        """, (id_pelanggan,))
        riwayat_pesanan = cur.fetchall()
        cur.close()
    return dict(riwayat_pesanan=riwayat_pesanan)

# ═══════════════════════════════════════════
# SISI PELANGGAN
# ═══════════════════════════════════════════

@app.route('/publik/login', methods=['POST'])
def publik_login():
    identitas = request.form.get('identitas', '').strip()
    cur = mysql.connection.cursor()
    cur.execute("SELECT id_pelanggan, nama FROM pelanggan WHERE email = %s OR telepon = %s LIMIT 1", (identitas, identitas))
    pelanggan = cur.fetchone()
    cur.close()
    if pelanggan:
        session['publik_login'] = True
        session['id_pelanggan']  = pelanggan[0]
        session['id_nama']       = pelanggan[1]
        flash(f"Selamat datang kembali, {pelanggan[1]}!")
        return redirect(url_for('publik_dashboard'))
    else:
        flash("Email atau Nomor Telepon tidak terdaftar dalam riwayat transaksi kami.")
        return redirect(request.referrer or url_for('homepage'))

@app.route('/publik/dashboard')
def publik_dashboard():
    if 'publik_login' not in session:
        flash("Silakan masukkan Email / Nomor Telepon Anda terlebih dahulu.")
        return redirect(url_for('homepage'))
    id_pelanggan = session['id_pelanggan']
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.id_pesanan, pw.nama_paket, p.tgl_berangkat, p.total_harga, p.status, p.created_at
        FROM pesanan p
        JOIN paket_wisata pw ON p.id_paket = pw.id_paket
        WHERE p.id_pelanggan = %s
        ORDER BY p.created_at DESC
    """, (id_pelanggan,))
    pesanan_saya = cur.fetchall()
    cur.close()
    profil = get_profil()
    return render_template('publik_dashboard.html',
                           title="Panel Pelanggan",
                           profil=profil,
                           pesanan_saya=pesanan_saya,
                           current_date=datetime.now().date())

@app.route('/publik/logout')
def publik_logout():
    session.pop('publik_login', None)
    session.pop('id_pelanggan', None)
    session.pop('id_nama', None)
    flash("Sesi Anda berhasil ditutup.")
    return redirect(url_for('homepage'))

@app.route('/paket/review/<int:id_paket>', methods=['POST'])
def tambah_review_publik(id_paket):
    if 'publik_login' not in session:
        flash('Silakan masuk terlebih dahulu.')
        return redirect(url_for('homepage'))
    id_pelanggan = session.get('id_pelanggan')
    rating   = int(request.form.get('rating', 5))
    komentar = request.form.get('komentar', '').strip()
    cur = mysql.connection.cursor()
    try:
        cur.execute("""
            INSERT INTO review (id_paket, id_pelanggan, rating, komentar)
            VALUES (%s, %s, %s, %s)
        """, (id_paket, id_pelanggan, rating, komentar))
        mysql.connection.commit()
        flash('Terima kasih! Ulasan sukses ditambahkan.')
    except Exception as e:
        print(f"DEBUG ERROR: {e}")
        mysql.connection.rollback()
        flash(f'Gagal menyimpan ulasan: {str(e)}')
    finally:
        cur.close()
    update_paket_rating(id_paket)
    return redirect(url_for('publik_dashboard'))

@app.route('/galeri/unggah-publik', methods=['POST'])
def unggah_galeri_publik():
    if 'publik_login' not in session:
        flash('Silakan masuk terlebih dahulu.')
        return redirect(url_for('homepage'))
    judul     = request.form.get('judul', 'Kiriman Traveler')
    deskripsi = request.form.get('deskripsi', '')
    gambar    = request.files.get('gambar')
    if gambar and gambar.filename != '':
        nama_file = secure_filename(gambar.filename)
        gambar.save(os.path.join(UPLOAD_FOLDER_GALERI, nama_file))
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO galeri (judul, deskripsi, gambar, status)
            VALUES (%s, %s, %s, 'pending')
        """, (judul, deskripsi, nama_file))
        mysql.connection.commit()
        cur.close()
        flash('Foto berhasil dikirim! Menunggu persetujuan Admin sebelum tampil di galeri.')
    else:
        flash('Berkas foto tidak valid.')
    return redirect(url_for('publik_dashboard'))

# ═══════════════════════════════════════════
# PUBLIK ROUTING
# ═══════════════════════════════════════════

@app.route('/')
def homepage():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id_paket, nama_paket, kota_tujuan, harga, gambar, rating FROM paket_wisata ORDER BY rating DESC LIMIT 6")
    paket_unggulan = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM paket_wisata")
    total_paket = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM pesanan")
    total_pesanan = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM pelanggan")
    total_pelanggan = cur.fetchone()[0]
    cur.execute("""
        SELECT r.id_review, r.id_paket, pl.nama, r.rating, r.komentar
        FROM review r
        JOIN pelanggan pl ON r.id_pelanggan = pl.id_pelanggan
        ORDER BY r.created_at DESC LIMIT 3
    """)
    ulasan_list = cur.fetchall()
    cur.close()
    profil = get_profil()
    return render_template('index.html',
                           title="Beranda",
                           paket_unggulan=paket_unggulan,
                           total_paket=total_paket,
                           total_pesanan=total_pesanan,
                           total_pelanggan=total_pelanggan,
                           ulasan_list=ulasan_list,
                           profil=profil)

@app.route('/galeri')
def publik_galeri():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM galeri WHERE status='approved' ORDER BY created_at DESC")
    galeri_list = cur.fetchall()
    cur.close()
    profil = get_profil()
    return render_template('publik_gallery.html', title="Galeri", galeri_list=galeri_list, profil=profil)

@app.route('/paket')
def publik_paket():
    kota_filter = request.args.get('kota', 'all')
    cur = mysql.connection.cursor()
    if kota_filter == 'all':
        cur.execute("SELECT * FROM paket_wisata ORDER BY rating DESC")
    else:
        cur.execute("SELECT * FROM paket_wisata WHERE kota_tujuan=%s ORDER BY rating DESC", (kota_filter.capitalize(),))
    paket_list = cur.fetchall()
    cur.close()
    profil = get_profil()
    return render_template('publik_paket.html', title="Paket Kami", paket_list=paket_list, kota_filter=kota_filter, profil=profil)

@app.route('/paket/<int:id_paket>')
def detail_paket(id_paket):
    cur = mysql.connection.cursor()
    # ── Gunakan SELECT eksplisit agar index kolom selalu pasti ──
    cur.execute("""
        SELECT id_paket, nama_paket, kota_tujuan, kategori, harga,
               durasi_hari, minat, deskripsi, gambar, rating,
               created_at, fasilitas, itinerary
        FROM paket_wisata WHERE id_paket = %s
    """, (id_paket,))
    # [0]=id_paket  [1]=nama_paket  [2]=kota_tujuan  [3]=kategori
    # [4]=harga     [5]=durasi_hari [6]=minat        [7]=deskripsi
    # [8]=gambar    [9]=rating      [10]=created_at
    # [11]=fasilitas [12]=itinerary
    paket = cur.fetchone()
    if not paket:
        flash('Paket wisata tidak ditemukan.')
        cur.close()
        return redirect(url_for('publik_paket'))
    cur.execute("""
        SELECT id_galeri, judul, deskripsi, gambar, created_at
        FROM galeri
        WHERE id_paket = %s AND status = 'approved'
        ORDER BY created_at DESC
    """, (id_paket,))
    galeri_list = cur.fetchall()
    cur.close()
    profil = get_profil()
    return render_template('publik_detail_paket.html',
                           title=paket[1],
                           paket=paket,
                           galeri_list=galeri_list,
                           profil=profil)
                           
@app.route('/about')
def publik_about():
    profil = get_profil()
    return render_template('publik_about.html', title="About Us", profil=profil)

@app.route('/pesan/<int:id_paket>', methods=['GET', 'POST'])
def pesan_paket(id_paket):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id_paket, nama_paket, kota_tujuan, kategori, harga, durasi_hari, minat, deskripsi, gambar, rating
        FROM paket_wisata WHERE id_paket=%s
    """, (id_paket,))
    paket = cur.fetchone()
    cur.close()
    if not paket:
        flash('Paket tidak ditemukan')
        return redirect(url_for('publik_paket'))

    if request.method == 'POST':
        nama         = request.form['nama']
        email        = request.form.get('email', '').strip()
        telepon      = request.form['telepon'].strip()
        tgl_berangkat = request.form['tgl_berangkat']
        jumlah       = int(request.form['jumlah_orang'])
        catatan      = request.form.get('catatan', '')
        total        = paket[4] * jumlah
        cur = mysql.connection.cursor()
        cur.execute("SELECT id_pelanggan FROM pelanggan WHERE email = %s OR telepon = %s LIMIT 1", (email, telepon))
        pelanggan_lama = cur.fetchone()
        if pelanggan_lama:
            id_pelanggan = pelanggan_lama[0]
        else:
            cur.execute("INSERT INTO pelanggan (nama, email, telepon, alamat) VALUES (%s,%s,%s,%s)",
                        (nama, email, telepon, request.form.get('alamat', '')))
            mysql.connection.commit()
            id_pelanggan = cur.lastrowid
        cur.execute("""
            INSERT INTO pesanan (id_pelanggan, id_paket, tgl_pesan, tgl_berangkat, jumlah_orang, total_harga, status, catatan)
            VALUES (%s,%s,CURDATE(),%s,%s,%s,'pending',%s)
        """, (id_pelanggan, id_paket, tgl_berangkat, jumlah, total, catatan))
        mysql.connection.commit()
        id_pesanan = cur.lastrowid
        cur.close()
        return redirect(url_for('konfirmasi_pesanan', id_pesanan=id_pesanan))

    profil = get_profil()
    return render_template('publik_pesan.html', title="Pemesanan", paket=paket, profil=profil, now=datetime.now())

@app.route('/konfirmasi/<int:id_pesanan>', methods=['GET', 'POST'])
def konfirmasi_pesanan(id_pesanan):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, pl.nama, pl.email, pl.telepon, pw.nama_paket, pw.harga, pw.gambar, pw.kota_tujuan
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan=pl.id_pelanggan
        JOIN paket_wisata pw ON p.id_paket=pw.id_paket
        WHERE p.id_pesanan=%s
    """, (id_pesanan,))
    pesanan = cur.fetchone()
    cur.close()
    if request.method == 'POST':
        return redirect(url_for('sukses_pembayaran', id_pesanan=id_pesanan))
    profil = get_profil()
    return render_template('publik_konfirmasi.html', title="Konfirmasi Pembayaran", pesanan=pesanan, profil=profil)

@app.route('/sukses/<int:id_pesanan>')
def sukses_pembayaran(id_pesanan):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, pl.nama, pw.nama_paket, pw.kota_tujuan
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan=pl.id_pelanggan
        JOIN paket_wisata pw ON p.id_paket=pw.id_paket
        WHERE p.id_pesanan=%s
    """, (id_pesanan,))
    pesanan = cur.fetchone()
    cur.close()
    profil = get_profil()
    return render_template('publik_sukses.html', title="Pembayaran Berhasil", pesanan=pesanan, profil=profil)

@app.route('/rekomendasi', methods=['GET', 'POST'])
def rekomendasi():
    profil = get_profil()
    result = None
    form_data = {}
    if request.method == 'POST':
        nama        = request.form.get('nama', '')
        budget      = int(request.form.get('budget', 500000))
        kota        = request.form.get('kota', '')
        rating_min  = float(request.form.get('rating_min', 1.0))
        minat_values = [int(request.form.get(m, 0)) for m in MINAT_LIST]
        minat_dipilih = [LABEL_MINAT[i] for i, v in enumerate(minat_values) if v == 1]
        form_data = {'nama': nama, 'budget': budget, 'kota': kota,
                     'rating_min': rating_min, 'minat_values': minat_values}
        if ML_READY and kota:
            try:
                kota_encoded = le_kota.transform([kota])[0]
                features = np.array([[budget, kota_encoded] + minat_values])
                features_scaled = scaler.transform(features)
                proba   = model.predict_proba(features_scaled)[0]
                classes = model.classes_
                top3_idx = np.argsort(proba)[::-1][:3]
                top3_ids = [(int(classes[i]), round(proba[i]*100, 1)) for i in top3_idx]
                cur = mysql.connection.cursor()
                paket_result = []
                for id_p, pct in top3_ids:
                    cur.execute("SELECT * FROM paket_wisata WHERE id_paket=%s", (id_p,))
                    row = cur.fetchone()
                    if row and row[4] <= budget and row[9] >= rating_min:
                        paket_result.append({'paket': row, 'cocok': pct})
                cur.close()
                if not paket_result:
                    raise Exception("Fallback")
                result = {'nama': nama, 'budget': budget, 'kota': kota,
                          'minat_dipilih': minat_dipilih, 'paket_list': paket_result, 'mode': 'ml'}
            except Exception:
                pass
        if result is None:
            cur = mysql.connection.cursor()
            query  = "SELECT * FROM paket_wisata WHERE harga <= %s AND rating >= %s"
            params = [budget, rating_min]
            if kota:
                query += " AND kota_tujuan=%s"
                params.append(kota)
            query += " ORDER BY rating DESC LIMIT 6"
            cur.execute(query, params)
            rows = cur.fetchall()
            cur.close()
            paket_result = [{'paket': r, 'cocok': None} for r in rows]
            result = {'nama': nama, 'budget': budget, 'kota': kota,
                      'minat_dipilih': minat_dipilih, 'paket_list': paket_result, 'mode': 'filter'}
    return render_template('publik_rekomendasi.html', title="Rekomendasi Wisata",
                           kota_list=KOTA_LIST, label_minat=LABEL_MINAT,
                           minat_list=MINAT_LIST, result=result, form_data=form_data, profil=profil)

# ═══════════════════════════════════════════
# ADMIN AREA
# ═══════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'login' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admin WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user[3], password):
            session['login'] = True
            session['nama']  = user[1]
            session['email'] = user[2]
            session['role']  = user[4]
            return redirect(url_for('dashboard'))
        flash('Email atau password salah')
    return render_template('login.html', title="Login Admin")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@login_required
def dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) FROM pesanan")
    total_pesanan = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM pelanggan")
    total_pelanggan = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM paket_wisata")
    total_paket = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(jumlah),0) FROM transaksi WHERE jenis='pemasukan'")
    total_pendapatan = cur.fetchone()[0]
    cur.execute("""
        SELECT p.id_pesanan, pl.nama, pw.nama_paket, p.tgl_berangkat, p.total_harga, p.status
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan=pl.id_pelanggan
        JOIN paket_wisata pw ON p.id_paket=pw.id_paket
        ORDER BY p.created_at DESC LIMIT 5
    """)
    pesanan_terbaru = cur.fetchall()
    cur.execute("""
        SELECT DATE_FORMAT(tgl_transaksi,'%Y-%m') as bln, SUM(jumlah)
        FROM transaksi WHERE jenis='pemasukan'
        GROUP BY bln ORDER BY bln DESC LIMIT 6
    """)
    chart_data = cur.fetchall()
    cur.close()
    return render_template('dashboard.html', title="Dashboard", nama=session['nama'],
                           total_pesanan=total_pesanan, total_pelanggan=total_pelanggan,
                           total_paket=total_paket, total_pendapatan=total_pendapatan,
                           pesanan_terbaru=pesanan_terbaru, chart_data=chart_data)

# ── FIX: query eksplisit agar index kolom di template selalu pasti ─────
@app.route('/admin/paket')
@login_required
def paket():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id_paket, nama_paket, kota_tujuan, kategori, harga,
               durasi_hari, minat, deskripsi, gambar, rating,
               created_at, fasilitas, itinerary
        FROM paket_wisata ORDER BY id_paket
    """)
    # Urutan kolom dijamin:
    # [0]=id_paket  [1]=nama_paket  [2]=kota_tujuan  [3]=kategori
    # [4]=harga     [5]=durasi_hari [6]=minat        [7]=deskripsi
    # [8]=gambar    [9]=rating      [10]=created_at
    # [11]=fasilitas [12]=itinerary
    paket_list = cur.fetchall()
    cur.close()
    return render_template('paket.html', title="Manajemen Paket", paket_list=paket_list,
                           nama=session['nama'], minat_list=MINAT_LIST, label_minat=LABEL_MINAT)
# ───────────────────────────────────────────────────────────────────────

@app.route('/admin/paket/tambah', methods=['POST'])
@login_required
def tambah_paket():
    d         = request.form
    gambar    = request.files.get('gambar')
    nama_file = None

    if gambar and gambar.filename != '':
        nama_file = secure_filename(gambar.filename)
        gambar.save(os.path.join(UPLOAD_FOLDER_PAKET, nama_file))

    minat_string     = ",".join(request.form.getlist('minat'))
    fasilitas_string = build_fasilitas(request.form)
    itinerary_string = build_itinerary(request.form)

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO paket_wisata
            (nama_paket, kota_tujuan, kategori, harga, durasi_hari,
             minat, deskripsi, gambar, rating, fasilitas, itinerary)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 4.5, %s, %s)
    """, (d['nama_paket'], d['kota_tujuan'], d['kategori'],
          int(d['harga']), int(d['durasi_hari']),
          minat_string, d.get('deskripsi', ''), nama_file,
          fasilitas_string, itinerary_string))
    mysql.connection.commit()
    cur.close()

    flash('Paket berhasil ditambahkan')
    return redirect(url_for('paket'))

@app.route('/admin/paket/edit/<int:id>', methods=['POST'])
@login_required
def edit_paket(id):
    d      = request.form
    gambar = request.files.get('gambar')
    cur    = mysql.connection.cursor()

    minat_string     = ",".join(request.form.getlist('minat'))
    fasilitas_string = build_fasilitas(request.form)
    itinerary_string = build_itinerary(request.form)

    if gambar and gambar.filename != '':
        nama_file = secure_filename(gambar.filename)
        gambar.save(os.path.join(UPLOAD_FOLDER_PAKET, nama_file))
        cur.execute("""
            UPDATE paket_wisata
            SET nama_paket=%s, kota_tujuan=%s, kategori=%s, harga=%s,
                durasi_hari=%s, minat=%s, deskripsi=%s, gambar=%s,
                fasilitas=%s, itinerary=%s
            WHERE id_paket=%s
        """, (d['nama_paket'], d['kota_tujuan'], d['kategori'],
              int(d['harga']), int(d['durasi_hari']),
              minat_string, d.get('deskripsi', ''), nama_file,
              fasilitas_string, itinerary_string, id))
    else:
        cur.execute("""
            UPDATE paket_wisata
            SET nama_paket=%s, kota_tujuan=%s, kategori=%s, harga=%s,
                durasi_hari=%s, minat=%s, deskripsi=%s,
                fasilitas=%s, itinerary=%s
            WHERE id_paket=%s
        """, (d['nama_paket'], d['kota_tujuan'], d['kategori'],
              int(d['harga']), int(d['durasi_hari']),
              minat_string, d.get('deskripsi', ''),
              fasilitas_string, itinerary_string, id))

    mysql.connection.commit()
    cur.close()

    update_paket_rating(id)
    flash('Paket berhasil diperbarui')
    return redirect(url_for('paket'))

@app.route('/admin/paket/hapus/<int:id>')
@login_required
def hapus_paket(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM paket_wisata WHERE id_paket=%s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Paket berhasil dihapus')
    return redirect(url_for('paket'))

@app.route('/admin/galeri')
@login_required
def galeri():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id_galeri, judul, deskripsi, gambar, status FROM galeri ORDER BY created_at DESC")
    galeri_list = cur.fetchall()
    cur.close()
    return render_template('galeri.html', title="Manajemen Galeri", galeri_list=galeri_list, nama=session['nama'])

@app.route('/admin/galeri/tambah', methods=['POST'])
@login_required
def tambah_galeri():
    judul     = request.form['judul']
    deskripsi = request.form.get('deskripsi', '')
    gambar    = request.files.get('gambar')
    if gambar and gambar.filename:
        nama_file = secure_filename(gambar.filename)
        gambar.save(os.path.join(UPLOAD_FOLDER_GALERI, nama_file))
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO galeri (judul, deskripsi, gambar, status) VALUES (%s, %s, %s, 'approved')",
                    (judul, deskripsi, nama_file))
        mysql.connection.commit()
        cur.close()
        flash('Gambar galeri berhasil ditambahkan')
    else:
        flash('File gambar wajib diunggah')
    return redirect(url_for('galeri'))

@app.route('/admin/galeri/edit/<int:id>', methods=['POST'])
@login_required
def edit_galeri(id):
    judul     = request.form['judul']
    deskripsi = request.form.get('deskripsi', '')
    gambar    = request.files.get('gambar')
    cur = mysql.connection.cursor()
    if gambar and gambar.filename:
        nama_file = secure_filename(gambar.filename)
        gambar.save(os.path.join(UPLOAD_FOLDER_GALERI, nama_file))
        cur.execute("UPDATE galeri SET judul=%s, deskripsi=%s, gambar=%s WHERE id_galeri=%s",
                    (judul, deskripsi, nama_file, id))
    else:
        cur.execute("UPDATE galeri SET judul=%s, deskripsi=%s WHERE id_galeri=%s",
                    (judul, deskripsi, id))
    mysql.connection.commit()
    cur.close()
    flash('Data galeri berhasil diperbarui')
    return redirect(url_for('galeri'))

@app.route('/admin/galeri/hapus/<int:id>')
@login_required
def hapus_galeri(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM galeri WHERE id_galeri=%s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Gambar galeri berhasil dihapus')
    return redirect(url_for('galeri'))

@app.route('/admin/galeri/approve/<int:id>')
@login_required
def approve_galeri(id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE galeri SET status='approved' WHERE id_galeri=%s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Foto berhasil disetujui dan sekarang tertampil di Galeri Publik!')
    return redirect(url_for('galeri'))

@app.route('/admin/galeri/reject/<int:id>')
@login_required
def reject_galeri(id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE galeri SET status='rejected' WHERE id_galeri=%s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('Foto telah ditolak dan tidak akan dimunculkan di Galeri Publik.')
    return redirect(url_for('galeri'))

@app.route('/admin/pesanan')
@login_required
def pesanan():
    status_filter = request.args.get('filter', 'semua')
    cur = mysql.connection.cursor()
    base_query = """
        SELECT p.id_pesanan, pl.nama, pl.telepon, pw.nama_paket, pw.kota_tujuan,
               p.tgl_berangkat, p.jumlah_orang, p.total_harga, p.status, p.created_at
        FROM pesanan p
        JOIN pelanggan pl ON p.id_pelanggan=pl.id_pelanggan
        JOIN paket_wisata pw ON p.id_paket=pw.id_paket
    """
    if status_filter == 'terdekat':
        query = base_query + " WHERE p.tgl_berangkat >= CURDATE() AND p.tgl_berangkat <= DATE_ADD(CURDATE(), INTERVAL 30 DAY) ORDER BY p.tgl_berangkat ASC"
    elif status_filter == 'selesai':
        query = base_query + " WHERE p.tgl_berangkat < CURDATE() ORDER BY p.tgl_berangkat DESC"
    else:
        query = base_query + " ORDER BY p.created_at DESC"
    cur.execute(query)
    pesanan_list = cur.fetchall()
    cur.close()
    return render_template('pesanan.html',
                           title="Manajemen Pesanan",
                           pesanan_list=pesanan_list,
                           nama=session['nama'],
                           filter=status_filter,
                           now=datetime.now())

@app.route('/admin/pesanan/update/<int:id>', methods=['POST'])
@login_required
def update_status_pesanan(id):
    status = request.form['status']
    cur = mysql.connection.cursor()
    cur.execute("UPDATE pesanan SET status=%s WHERE id_pesanan=%s", (status, id))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('pesanan'))

@app.route('/admin/pelanggan')
@login_required
def pelanggan():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT pl.id_pelanggan, pl.nama, pl.email, pl.telepon, pl.alamat, pl.created_at,
               COUNT(p.id_pesanan) as total_pesanan
        FROM pelanggan pl
        LEFT JOIN pesanan p ON pl.id_pelanggan = p.id_pelanggan
        GROUP BY pl.id_pelanggan
        ORDER BY pl.created_at DESC
    """)
    pelanggan_list = cur.fetchall()
    cur.close()
    return render_template('pelanggan.html',
                           title="Data Pelanggan",
                           pelanggan_list=pelanggan_list,
                           nama=session.get('nama'))

@app.route('/admin/keuangan')
@login_required
def keuangan():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COALESCE(SUM(jumlah),0) FROM transaksi WHERE jenis='pemasukan'")
    total_masuk = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(jumlah),0) FROM transaksi WHERE jenis='pengeluaran'")
    total_keluar = cur.fetchone()[0]
    saldo = total_masuk - total_keluar
    cur.execute("""
        SELECT t.id_transaksi, t.jenis, t.jumlah, t.keterangan, t.tgl_transaksi, p.id_pesanan
        FROM transaksi t
        LEFT JOIN pesanan p ON t.id_pesanan=p.id_pesanan
        ORDER BY t.tgl_transaksi DESC LIMIT 50
    """)
    transaksi_list = cur.fetchall()
    cur.execute("""
        SELECT DATE_FORMAT(tgl_transaksi,'%Y-%m') as bln,
               SUM(CASE WHEN jenis='pemasukan' THEN jumlah ELSE 0 END) as masuk,
               SUM(CASE WHEN jenis='pengeluaran' THEN jumlah ELSE 0 END) as keluar
        FROM transaksi GROUP BY bln ORDER BY bln DESC LIMIT 6
    """)
    chart_keuangan = cur.fetchall()
    cur.close()
    return render_template('keuangan.html', title="Keuangan & Laporan", nama=session['nama'],
                           total_masuk=total_masuk, total_keluar=total_keluar, saldo=saldo,
                           transaksi_list=transaksi_list, chart_keuangan=chart_keuangan)

@app.route('/admin/keuangan/tambah', methods=['POST'])
@login_required
def tambah_transaksi():
    d = request.form
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO transaksi (jenis, jumlah, keterangan, tgl_transaksi)
        VALUES (%s,%s,%s,%s)
    """, (d['jenis'], int(d['jumlah']), d['keterangan'], d['tgl_transaksi']))
    mysql.connection.commit()
    cur.close()
    flash('Transaksi berhasil ditambahkan')
    return redirect(url_for('keuangan'))

@app.route('/admin/pengaturan')
@login_required
def pengaturan():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM admin")
    users = cur.fetchall()
    cur.execute("SELECT * FROM profil_perusahaan LIMIT 1")
    profil_row = cur.fetchone()
    cur.close()
    return render_template('pengaturan.html', title="Pengaturan", users=users,
                           nama=session['nama'], profil_row=profil_row)

@app.route('/tambah_user', methods=['POST'])
@login_required
def tambah_user():
    nama          = request.form['nama']
    email         = request.form['email']
    password      = request.form['password']
    role          = request.form['role']
    hash_password = generate_password_hash(password)
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO admin (nama, email, password, role) VALUES (%s,%s,%s,%s)",
                (nama, email, hash_password, role))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('pengaturan'))

@app.route('/hapus_user/<int:id>')
@login_required
def hapus_user(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM admin WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('pengaturan'))

@app.route('/update_profil', methods=['POST'])
@login_required
def update_profil():
    d = request.form
    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM profil_perusahaan LIMIT 1")
    row = cur.fetchone()
    if row:
        cur.execute("""
            UPDATE profil_perusahaan SET nama=%s, email=%s, telepon=%s, alamat=%s, deskripsi=%s
            WHERE id=%s
        """, (d['nama'], d['email'], d['telepon'], d['alamat'], d.get('deskripsi', ''), row[0]))
    else:
        cur.execute("""
            INSERT INTO profil_perusahaan (nama, email, telepon, alamat, deskripsi)
            VALUES (%s,%s,%s,%s,%s)
        """, (d['nama'], d['email'], d['telepon'], d['alamat'], d.get('deskripsi', '')))
    mysql.connection.commit()
    cur.close()
    flash('Profil perusahaan berhasil diperbarui')
    return redirect(url_for('pengaturan'))

if __name__ == '__main__':
    app.run(debug=True)