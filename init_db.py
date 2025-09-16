from app import app, db, bcrypt
from database import User, Guru, OrangTua, Siswa

def init_database():
    with app.app_context():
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
        
        try:
            db.session.commit()
            print("Database initialized successfully!")
            print("Login Details:")
            print("Admin: username: admin, password: admin123")
            print("Guru: username: guru, password: guru123")
            print("Orang Tua: username: ortu, password: ortu123")
        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == '__main__':
    init_database()
