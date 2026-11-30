# Đo MMS-TTS và OmniVoice trong Vọng

Ba script trong thư mục này tạo ra số liệu cho chương Vọng của báo cáo. Bộ thử có 10 câu tiếng Việt chia thành năm nhóm: câu thường, câu có số, câu lẫn tiếng Anh, câu dài và câu nhiều thanh điệu. OmniVoice dùng giọng có sẵn "Nữ, giọng vừa" làm giọng mẫu, seed cố định là 42. Có sáu cấu hình. MMS-TTS và OmniVoice 16 bước mỗi mô hình chạy hai lần, một lần bật và một lần tắt chuẩn hoá. Thêm vào đó là OmniVoice 8 bước và 32 bước, đều bật chuẩn hoá.

| Script | Việc | Kết quả |
| --- | --- | --- |
| `run_bench.py` | Gửi 60 job qua API của server đang chạy, tải WAV về | `out\results.json`, `out\wav\` |
| `asr_cer.py` | Whisper large-v3-turbo chép lại, tính CER, WER, RTF | `out\results_asr.json`, `out\summary.json` |
| `sim_mos.py` | SIM bằng ECAPA-TDNN (SpeechBrain), MOS dự đoán bằng SQUIM (torchaudio) | `out\results_sim_mos.json`, `out\summary_sim_mos.json` |

## Cài đặt

Chạy mọi lệnh trong Git CMD, tại thư mục `web\` của repo. Máy cần Python 3.10 trở lên, GPU NVIDIA và ffmpeg. Server dùng ffmpeg để đọc giọng mẫu, còn Whisper dùng nó để đọc file WAV khi chấm. Sau khi cài ffmpeg, mở lại Git CMD để PATH nhận đường dẫn mới.

```bat
winget install Gyan.FFmpeg
```

```bat
py -3.10 -m venv .venv
```

```bat
.venv\Scripts\activate.bat
```

Cài PyTorch bản CUDA trước. Nếu bỏ qua bước này, pip sẽ lấy bản PyTorch chỉ chạy trên CPU. Lệnh dưới đây dùng cho CUDA 12.8. Với driver khác, lấy lệnh phù hợp ở https://pytorch.org/get-started/locally/.

```bat
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
```

```bat
pip install -r requirements.txt omnivoice
```

```bat
pip install -r bench\requirements.txt
```

`bench\requirements.txt` thêm SpeechBrain cho phép đo SIM. Tệp này giữ `ruamel.yaml` ở bản 0.17.x vì bản mới hơn làm SpeechBrain 1.1.2 báo lỗi `'Loader' object has no attribute 'max_depth'`.

Kiểm tra PyTorch đã thấy GPU, lệnh phải in ra `True`:

```bat
python -c "import torch; print(torch.cuda.is_available())"
```

## Chạy

Bước 1. Khởi động server với mô hình thật. Không dùng `--mock`, vì `run_bench.py` sẽ dừng ngay nếu gặp server mô phỏng.

```bat
python -m backend.serve --port 8000
```

Mọi job phải được sinh mới. Vì vậy hãy xoá cache bằng nút *Xoá cache* ở cuối trang, hoặc bằng lệnh sau. Nếu còn kết quả lấy từ cache, `run_bench.py` sẽ dừng và báo lỗi.

```bat
curl -X POST http://localhost:8000/api/cache/clear
```

Bước 2. Mở một cửa sổ Git CMD khác ở thư mục `web\`, kích hoạt môi trường rồi sinh audio. Script tự đợi server nạp xong cả hai mô hình. Trước khi đo, nó chạy một câu khởi động để thời gian mã hoá giọng mẫu không bị tính vào RTF.

```bat
.venv\Scripts\activate.bat
```

```bat
python bench\run_bench.py
```

Bước 3. Tính CER, WER và RTF:

```bat
python bench\asr_cer.py
```

Bước 4. Tính SIM và MOS dự đoán:

```bat
python bench\sim_mos.py
```

Lần chạy đầu, `asr_cer.py` tải Whisper large-v3-turbo, còn `sim_mos.py` tải ECAPA-TDNN và SQUIM. Mặc định cả ba script dùng thư mục `bench\out\`. Muốn đổi thư mục, thêm `--out <thư mục>`. Nếu server chạy ở máy khác hoặc cổng khác, thêm `--base http://<địa chỉ>:<cổng>` cho `run_bench.py`. Thư mục `bench\out\` đã có trong `.gitignore`.

## Kết quả của nhóm

Khi nhóm đo, OmniVoice chạy trên GPU và MMS-TTS chạy trên CPU. Cả hai đều bật chuẩn hoá tiếng Việt.

| Chỉ số | MMS-TTS | Omni 8 bước | Omni 16 bước | Omni 32 bước |
| --- | --- | --- | --- | --- |
| CER (%) | 10,0 | 4,3 | 6,3 | 2,9 |
| WER (%) | 16,7 | 6,4 | 8,8 | 5,4 |
| RTF | 0,10 | 0,50 | 0,95 | 1,84 |
| SIM (ECAPA) | 0,19 | 0,71 | 0,73 | 0,72 |
| MOS dự đoán | 2,27 | 2,57 | 2,83 | 2,40 |

Với nhóm câu có số, tắt chuẩn hoá làm CER của MMS-TTS lên 74,8% và của OmniVoice 16 bước lên 21,5%. Khi bật chuẩn hoá, hai con số này là 7,4% và 4,9%.

Để biết một mức SIM là cao hay thấp, `sim_mos.py` in thêm vài mốc so sánh. So với các giọng nam có sẵn, giọng mẫu đạt SIM từ 0,08 đến 0,26. So với các giọng nữ khác, con số này từ 0,42 đến 0,49. Riêng "Nữ, giọng cao" đạt 0,82, nhiều khả năng vì cùng một người đọc trong FLEURS. Hai nửa của chính giọng mẫu đạt 0,64. Trên thang SQUIM, giọng mẫu thật được 3,98 điểm.

RTF phụ thuộc phần cứng nên chạy trên máy khác sẽ ra số khác. Dù cùng seed, CER, SIM và MOS vẫn có thể lệch một chút giữa các phiên bản PyTorch và giữa CPU với GPU.

## Lưu ý khi đọc số

MOS ở đây là điểm mô hình SQUIM dự đoán, không phải điểm người nghe chấm. SQUIM lại học chủ yếu trên tiếng Anh, nên chỉ dùng điểm này để so các cấu hình với nhau. SIM được đo bằng ECAPA-TDNN, trong khi bài báo OmniVoice dùng WavLM-large, nên không so trực tiếp với số trong bài. Bộ thử chỉ có 10 câu và một giọng mẫu. Vì vậy, chênh lệch CER dưới khoảng 2 điểm phần trăm chưa đủ để kết luận cấu hình nào tốt hơn.
