from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, guru, orang_tua
    nama = db.Column(db.String(100), nullable=False)
    
    # Untuk guru
    guru_id = db.Column(db.String(20), db.ForeignKey('guru.id'), nullable=True)
    guru = db.relationship('Guru', backref='user', uselist=False)
    
    # Untuk orang tua
    orang_tua_id = db.Column(db.String(20), db.ForeignKey('orang_tua.id'), nullable=True)
    orang_tua = db.relationship('OrangTua', backref='user', uselist=False)

class Siswa(db.Model):
    id = db.Column(db.String(20), primary_key=True)  # ID dari kartu pelajar
    nama = db.Column(db.String(100), nullable=False)
    kelas = db.Column(db.String(10), nullable=False)
    jurusan = db.Column(db.String(50), nullable=False)
    orang_tua_id = db.Column(db.String(20), db.ForeignKey('orang_tua.id'), nullable=False)
    orang_tua = db.relationship('OrangTua', backref='siswa')
    
    # QR Code data
    qr_code = db.Column(db.Text, nullable=False)
    
    absensi = db.relationship('Absensi', backref='siswa', lazy=True)

class Guru(db.Model):
    id = db.Column(db.String(20), primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    mata_pelajaran = db.Column(db.String(100), nullable=False)
    
    absensi = db.relationship('AbsensiGuru', backref='guru', lazy=True)

class OrangTua(db.Model):
    id = db.Column(db.String(20), primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    no_telepon = db.Column(db.String(15), nullable=False)
    alamat = db.Column(db.Text, nullable=False)

class Absensi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    siswa_id = db.Column(db.String(20), db.ForeignKey('siswa.id'), nullable=False)
    tanggal = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    jam_masuk = db.Column(db.Time, nullable=True)
    jam_pulang = db.Column(db.Time, nullable=True)
    status = db.Column(db.String(10), nullable=False, default='hadir')  # hadir, sakit, alpha
    lokasi = db.Column(db.String(100), nullable=False)  # Koordinat GPS

class AbsensiGuru(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    guru_id = db.Column(db.String(20), db.ForeignKey('guru.id'), nullable=False)
    tanggal = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    jam_masuk = db.Column(db.Time, nullable=False)
    jam_pulang = db.Column(db.Time, nullable=True)
    kelas = db.Column(db.String(10), nullable=False)
    mata_pelajaran = db.Column(db.String(100), nullable=False)
    lokasi = db.Column(db.String(100), nullable=False)  # Koordinat GPS
