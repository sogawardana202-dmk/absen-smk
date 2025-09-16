from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from database import db, User, Siswa, Guru, OrangTua, Absensi, AbsensiGuru
from config import Config
from datetime import datetime, time, date
import json
import os
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)
bcrypt = Bcrypt(app)

db.init_app(app)

# Dekorator untuk memeriksa login
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Dekorator untuk memeriksa role
def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') not in roles:
                flash('Anda tidak memiliki akses ke halaman ini', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session['nama'] = user.nama
            
            flash('Login berhasil!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    role = session.get('role')
    
    if role == 'admin':
        return redirect(url_for('dashboard_admin'))
    elif role == 'guru':
        return redirect(url_for('dashboard_guru'))
    elif role == 'orang_tua':
        return redirect(url_for('dashboard_ortu'))
    
    return redirect(url_for('login'))

@app.route('/dashboard/admin')
@login_required
@role_required(['admin'])
def dashboard_admin():
    total_siswa = Siswa.query.count()
    total_guru = Guru.query.count()
    total_ortu = OrangTua.query.count()
    
    # Hitung persentase kehadiran hari ini
    today = date.today()
    absensi_hari_ini = Absensi.query.filter_by(tanggal=today).all()
    
    hadir_hari_ini = sum(1 for a in absensi_hari_ini if a.status == 'hadir')
    sakit_hari_ini = sum(1 for a in absensi_hari_ini if a.status == 'sakit')
    alpha_hari_ini = sum(1 for a in absensi_hari_ini if a.status == 'alpha')
    
    total_absensi = len(absensi_hari_ini)
    
    persen_hadir = (hadir_hari_ini / total_absensi * 100) if total_absensi > 0 else 0
    persen_sakit = (sakit_hari_ini / total_absensi * 100) if total_absensi > 0 else 0
    persen_alpha = (alpha_hari_ini / total_absensi * 100) if total_absensi > 0 else 0
    
    return render_template('dashboard_admin.html', 
                         total_siswa=total_siswa,
                         total_guru=total_guru,
                         total_ortu=total_ortu,
                         persen_hadir=persen_hadir,
                         persen_sakit=persen_sakit,
                         persen_alpha=persen_alpha,
                         hadir_hari_ini=hadir_hari_ini,
                         sakit_hari_ini=sakit_hari_ini,
                         alpha_hari_ini=alpha_hari_ini,
                         total_absensi=total_absensi)

@app.route('/dashboard/guru')
@login_required
@role_required(['guru'])
def dashboard_guru():
    # Dapatkan user_id dari session
    user_id = session.get('user_id')
    
    # Dapatkan objek guru berdasarkan user_id
    user = User.query.filter_by(id=user_id).first()
    guru = None
    
    if user and user.guru_id:
        guru = Guru.query.filter_by(id=user.guru_id).first()
    
    if not guru:
        flash('Data guru tidak ditemukan', 'danger')
        return redirect(url_for('logout'))
    
    # Ambil absensi guru bulan ini
    today = date.today()
    first_day = date(today.year, today.month, 1)
    
    absensi_guru = AbsensiGuru.query.filter(
        AbsensiGuru.guru_id == guru.id,
        AbsensiGuru.tanggal >= first_day
    ).all()
    
    # Hitung persentase kehadiran
    total_hari_kerja = 20  # Asumsi 20 hari kerja per bulan
    hadir = len(absensi_guru)
    alpha = total_hari_kerja - hadir
    
    persen_hadir = (hadir / total_hari_kerja * 100) if total_hari_kerja > 0 else 0
    persen_alpha = (alpha / total_hari_kerja * 100) if total_hari_kerja > 0 else 0
    
    # Jika alpha lebih dari 3, tampilkan peringatan
    alpha_warning = alpha > 3
    
    return render_template('dashboard_guru.html',
                         guru=guru,
                         absensi_guru=absensi_guru,
                         persen_hadir=persen_hadir,
                         persen_alpha=persen_alpha,
                         alpha_warning=alpha_warning,
                         hadir=hadir,
                         alpha=alpha)

@app.route('/dashboard/orang_tua')
@login_required
@role_required(['orang_tua'])
def dashboard_ortu():
    # Dapatkan user_id dari session
    user_id = session.get('user_id')
    
    # Dapatkan objek orang_tua berdasarkan user_id
    user = User.query.filter_by(id=user_id).first()
    orang_tua = None
    
    if user and user.orang_tua_id:
        orang_tua = OrangTua.query.filter_by(id=user.orang_tua_id).first()
    
    if not orang_tua:
        flash('Data orang tua tidak ditemukan', 'danger')
        return redirect(url_for('logout'))
    
    # Ambil data anak
    anak = Siswa.query.filter_by(orang_tua_id=orang_tua.id).first()
    
    if not anak:
        flash('Data siswa tidak ditemukan', 'danger')
        return redirect(url_for('logout'))
    
    # Ambil absensi bulan ini
    today = date.today()
    first_day = date(today.year, today.month, 1)
    
    absensi_anak = Absensi.query.filter(
        Absensi.siswa_id == anak.id,
        Absensi.tanggal >= first_day
    ).all()
    
    # Hitung persentase kehadiran
    total_hari = today.day  # Hari sampai hari ini
    hadir = sum(1 for a in absensi_anak if a.status == 'hadir')
    sakit = sum(1 for a in absensi_anak if a.status == 'sakit')
    alpha = total_hari - hadir - sakit
    
    persen_hadir = (hadir / total_hari * 100) if total_hari > 0 else 0
    persen_sakit = (sakit / total_hari * 100) if total_hari > 0 else 0
    persen_alpha = (alpha / total_hari * 100) if total_hari > 0 else 0
    
    return render_template('dashboard_ortu.html',
                         anak=anak,
                         absensi_anak=absensi_anak,
                         persen_hadir=persen_hadir,
                         persen_sakit=persen_sakit,
                         persen_alpha=persen_alpha,
                         hadir=hadir,
                         sakit=sakit,
                         alpha=alpha)

@app.route('/absensi', methods=['GET', 'POST'])
@login_required
def absensi():
    if request.method == 'POST':
        # Proses absensi berdasarkan role
        role = session.get('role')
        
        if role == 'siswa':
            return proses_absensi_siswa()
        elif role == 'guru':
            return proses_absensi_guru()
        else:
            flash('Anda tidak memiliki akses untuk absensi', 'danger')
            return redirect(url_for('dashboard'))
    
    return render_template('absensi.html')

def proses_absensi_siswa():
    # Implementasi proses absensi siswa
    siswa_id = request.form.get('siswa_id')
    jenis_absen = request.form.get('jenis_absen')  # masuk atau pulang
    lokasi = request.form.get('lokasi')
    
    # Verifikasi lokasi (harus di lingkungan sekolah)
    if not verifikasi_lokasi(lokasi):
        return jsonify({'success': False, 'message': 'Anda harus berada di lingkungan sekolah untuk melakukan absensi'})
    
    today = date.today()
    absensi = Absensi.query.filter_by(siswa_id=siswa_id, tanggal=today).first()
    
    if not absensi:
        # Absensi masuk
        absensi = Absensi(
            siswa_id=siswa_id,
            tanggal=today,
            jam_masuk=datetime.now().time(),
            status='hadir',
            lokasi=lokasi
        )
        db.session.add(absensi)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Absensi masuk berhasil'})
    else:
        # Absensi pulang
        if absensi.jam_pulang:
            return jsonify({'success': False, 'message': 'Anda sudah melakukan absensi pulang hari ini'})
        
        absensi.jam_pulang = datetime.now().time()
        db.session.commit()
        return jsonify({'success': True, 'message': 'Absensi pulang berhasil'})

def proses_absensi_guru():
    # Implementasi proses absensi guru
    guru_id = request.form.get('guru_id')
    kelas = request.form.get('kelas')
    mata_pelajaran = request.form.get('mata_pelajaran')
    lokasi = request.form.get('lokasi')
    
    # Verifikasi lokasi (harus di lingkungan sekolah)
    if not verifikasi_lokasi(lokasi):
        return jsonify({'success': False, 'message': 'Anda harus berada di lingkungan sekolah untuk melakukan absensi'})
    
    today = date.today()
    now = datetime.now().time()
    
    absensi = AbsensiGuru(
        guru_id=guru_id,
        tanggal=today,
        jam_masuk=now,
        kelas=kelas,
        mata_pelajaran=mata_pelajaran,
        lokasi=lokasi
    )
    
    db.session.add(absensi)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Absensi guru berhasil'})

def verifikasi_lokasi(lokasi):
    # Implementasi verifikasi lokasi
    # Dalam implementasi nyata, ini akan memverifikasi koordinat GPS
    # apakah berada dalam radius sekolah
    # Untuk demo, kita selalu return True
    return True

# CRUD endpoints untuk admin
@app.route('/admin/siswa', methods=['GET', 'POST'])
@login_required
@role_required(['admin'])
def crud_siswa():
    if request.method == 'POST':
        # Tambah siswa baru
        id = request.form.get('id')
        nama = request.form.get('nama')
        kelas = request.form.get('kelas')
        jurusan = request.form.get('jurusan')
        orang_tua_id = request.form.get('orang_tua_id')
        
        # Generate QR code (dalam implementasi nyata, gunakan library qrcode)
        qr_data = f"SMK1AIRPUTIH|{id}|{nama}"
        
        siswa = Siswa(
            id=id,
            nama=nama,
            kelas=kelas,
            jurusan=jurusan,
            orang_tua_id=orang_tua_id,
            qr_code=qr_data
        )
        
        db.session.add(siswa)
        db.session.commit()
        
        flash('Siswa berhasil ditambahkan', 'success')
        return redirect(url_for('crud_siswa'))
    
    # GET request - tampilkan daftar siswa
    semua_siswa = Siswa.query.all()
    return render_template('crud_siswa.html', siswa_list=semua_siswa)

# API untuk scan QR code
@app.route('/api/scan', methods=['POST'])
def api_scan():
    data = request.get_json()
    qr_data = data.get('qr_data')
    
    # Parse QR data
    parts = qr_data.split('|')
    if len(parts) < 3 or parts[0] != 'SMK1AIRPUTIH':
        return jsonify({'success': False, 'message': 'QR code tidak valid'})
    
    siswa_id = parts[1]
    siswa = Siswa.query.filter_by(id=siswa_id).first()
    
    if not siswa:
        return jsonify({'success': False, 'message': 'Siswa tidak ditemukan'})
    
    return jsonify({
        'success': True,
        'siswa': {
            'id': siswa.id,
            'nama': siswa.nama,
            'kelas': siswa.kelas,
            'jurusan': siswa.jurusan
        }
    })

# Route untuk menambahkan data awal (hanya untuk development)
@app.route('/init')
def init_data():
    # Hapus semua data yang ada
    db.drop_all()
    db.create_all()
    
    # Tambah admin
    hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
    admin = User(
        id='admin-001',
        username='admin',
        password=hashed_password,
        role='admin',
        nama='Administrator'
    )
    db.session.add(admin)
    
    # Tambah guru contoh
    guru1 = Guru(
        id='guru-001',
        nama='Budi Santoso, S.Pd',
        mata_pelajaran='Matematika'
    )
    db.session.add(guru1)
    
    hashed_password_guru = bcrypt.generate_password_hash('guru123').decode('utf-8')
    user_guru = User(
        id='user-guru-001',
        username='guru',
        password=hashed_password_guru,
        role='guru',
        nama='Budi Santoso, S.Pd',
        guru_id='guru-001'
    )
    db.session.add(user_guru)
    
    # Tambah orang tua contoh
    ortu1 = OrangTua(
        id='ortu-001',
        nama='Ahmad Rizky',
        no_telepon='081234567890',
        alamat='Jl. Merdeka No. 123'
    )
    db.session.add(ortu1)
    
    hashed_password_ortu = bcrypt.generate_password_hash('ortu123').decode('utf-8')
    user_ortu = User(
        id='user-ortu-001',
        username='ortu',
        password=hashed_password_ortu,
        role='orang_tua',
        nama='Ahmad Rizky',
        orang_tua_id='ortu-001'
    )
    db.session.add(user_ortu)
    
    # Tambah siswa contoh
    siswa1 = Siswa(
        id='siswa-001',
        nama='Rina Wijaya',
        kelas='XII',
        jurusan='Teknik Komputer dan Jaringan',
        orang_tua_id='ortu-001',
        qr_code='SMK1AIRPUTIH|siswa-001|Rina Wijaya'
    )
    db.session.add(siswa1)

       
    db.session.commit()
    
    return 'Data initialized successfully!'

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
