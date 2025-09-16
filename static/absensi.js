document.addEventListener('DOMContentLoaded', function() {
    const video = document.getElementById('qr-video');
    const scannerSection = document.getElementById('scanner-section');
    const resultSection = document.getElementById('result-section');
    const statusMessage = document.getElementById('status-message');
    const studentId = document.getElementById('student-id');
    const studentName = document.getElementById('student-name');
    const studentClass = document.getElementById('student-class');
    const studentMajor = document.getElementById('student-major');
    const btnMasuk = document.getElementById('btn-masuk');
    const btnPulang = document.getElementById('btn-pulang');
    
    let scanning = false;
    let currentStream = null;
    let scannedData = null;
    
    // Meminta akses kamera
    function startCamera() {
        navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } })
            .then(function(stream) {
                currentStream = stream;
                video.srcObject = stream;
                video.setAttribute('playsinline', true);
                video.play();
                scanning = true;
                requestAnimationFrame(tick);
            })
            .catch(function(err) {
                console.error("Error accessing camera: ", err);
                statusMessage.textContent = "Tidak dapat mengakses kamera. Pastikan Anda memberikan izin.";
                statusMessage.className = 'bg-red-100 text-red-800 p-4 rounded-lg mb-4';
                statusMessage.classList.remove('hidden');
            });
    }
    
    // Menghentikan kamera
    function stopCamera() {
        if (currentStream) {
            currentStream.getTracks().forEach(track => track.stop());
            currentStream = null;
        }
        scanning = false;
    }
    
    // Fungsi untuk memproses frame video
    function tick() {
        if (!scanning) return;
        
        if (video.readyState === video.HAVE_ENOUGH_DATA) {
            const canvas = document.createElement('canvas');
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            const context = canvas.getContext('2d');
            context.drawImage(video, 0, 0, canvas.width, canvas.height);
            
            const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
            const code = jsQR(imageData.data, imageData.width, imageData.height);
            
            if (code) {
                stopCamera();
                processQRCode(code.data);
            }
        }
        
        requestAnimationFrame(tick);
    }
    
    // Memproses data QR code
    function processQRCode(data) {
        fetch('/api/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ qr_data: data })
        })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                scannedData = result.siswa;
                displayStudentData(result.siswa);
                scannerSection.classList.add('hidden');
                resultSection.classList.remove('hidden');
            } else {
                showStatusMessage(result.message, 'error');
                setTimeout(startCamera, 2000);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showStatusMessage('Terjadi kesalahan saat memproses QR code', 'error');
            setTimeout(startCamera, 2000);
        });
    }
    
    // Menampilkan data siswa
    function displayStudentData(student) {
        studentId.textContent = student.id;
        studentName.textContent = student.nama;
        studentClass.textContent = student.kelas;
        studentMajor.textContent = student.jurusan;
    }
    
    // Menampilkan pesan status
    function showStatusMessage(message, type) {
        statusMessage.textContent = message;
        statusMessage.className = 'p-4 rounded-lg mb-4';
        
        if (type === 'success') {
            statusMessage.classList.add('bg-green-100', 'text-green-800');
        } else {
            statusMessage.classList.add('bg-red-100', 'text-red-800');
        }
        
        statusMessage.classList.remove('hidden');
    }
    
    // Handler untuk tombol absen masuk
    btnMasuk.addEventListener('click', function() {
        performAbsensi('masuk');
    });
    
    // Handler untuk tombol absen pulang
    btnPulang.addEventListener('click', function() {
        performAbsensi('pulang');
    });
    
    // Melakukan absensi
    function performAbsensi(jenis) {
        // Mendapatkan lokasi pengguna
        if (!navigator.geolocation) {
            showStatusMessage('Geolocation tidak didukung oleh browser Anda', 'error');
            return;
        }
        
        navigator.geolocation.getCurrentPosition(
            function(position) {
                const lokasi = `${position.coords.latitude},${position.coords.longitude}`;
                
                // Kirim data absensi ke server
                fetch('/absensi', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: `siswa_id=${scannedData.id}&jenis_absen=${jenis}&lokasi=${encodeURIComponent(lokasi)}`
                })
                .then(response => response.json())
                .then(result => {
                    if (result.success) {
                        showStatusMessage(result.message, 'success');
                    } else {
                        showStatusMessage(result.message, 'error');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showStatusMessage('Terjadi kesalahan saat melakukan absensi', 'error');
                });
            },
            function(error) {
                console.error('Error getting location:', error);
                showStatusMessage('Tidak dapat mendapatkan lokasi. Pastikan GPS diaktifkan.', 'error');
            }
        );
    }
    
    // Memulai kamera saat halaman dimuat
    startCamera();
});
