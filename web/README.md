# Vọng: studio nhân bản giọng nói tiếng Việt

Website demo cho đồ án Xử lý tiếng nói (hướng ứng dụng). Người dùng thu âm hoặc tải lên 3 đến 10 giây giọng mẫu và nhập văn bản. Sau đó họ chỉnh cấu hình, theo dõi tiến độ từng bước giải mã và nghe kết quả đọc bằng chính giọng đó.

Website có hai mô hình. Mô hình 1 là OmniVoice (Zhu et al., 2026, arXiv:2604.00688), một mô hình TTS zero-shot dựa trên diffusion language model. Mô hình 2 là MMS-TTS (Pratap et al., 2023) với checkpoint `facebook/mms-tts-vie`, kiến trúc VITS, lấy từ thư mục `mms_tts/` của nhóm. MMS-TTS chỉ có một giọng tiếng Việt cố định, không clone giọng và cho ra audio 16 kHz. Xem thêm ở mục [Mô hình 2: MMS-TTS](#mô-hình-2-mms-tts).

## Cấu trúc

```
backend/
  app.py              API FastAPI + phục vụ giao diện tĩnh
  serve.py            python -m backend.serve [--port 8000] [--mock]
  jobs.py             hàng đợi GPU một worker, tiến độ theo từng bước, huỷ giữa chừng
  store.py            4 lớp cache trên đĩa + RAM
  segment.py          tách câu để sinh theo lô và cache theo câu
  textnorm_vi.py      chuẩn hoá tiếng Việt: số, %, °C, ngày giờ, viết tắt
  audio.py            ffmpeg giải mã mọi định dạng, ghép câu
  engines/
    base.py           giao diện chung TTSEngine + tham số
    omnivoice_engine.py
    mms_engine.py     mô hình 2: MMS-TTS (VITS), không cần giọng mẫu
    mock_engine.py    engine mô phỏng để làm giao diện không cần GPU
frontend/             HTML, CSS, JS thuần (không cần build)
bench/                script đo CER, RTF, SIM, MOS cho báo cáo, xem bench/README.md
```

## Cài đặt

Mọi lệnh chạy tại thư mục `web\` của repo. Máy cần Python 3.10 trở lên, GPU NVIDIA và ffmpeg. Vọng dùng ffmpeg để đọc giọng mẫu dạng m4a, mp3, webm. Cài xong ffmpeg thì mở lại Git CMD để PATH nhận đường dẫn mới.

```bat
winget install Gyan.FFmpeg
```

```bat
py -3.10 -m venv .venv
```

```bat
.venv\Scripts\activate.bat
```

Cài PyTorch bản CUDA trước. Nếu bỏ bước này, `omnivoice` sẽ kéo về bản PyTorch chỉ chạy trên CPU. Lệnh dưới đây dành cho CUDA 12.8. Với driver khác, lấy lệnh phù hợp ở https://pytorch.org/get-started/locally/.

```bat
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
```

```bat
pip install -r requirements.txt omnivoice
```

Lệnh sau phải in ra `True`:

```bat
python -c "import torch; print(torch.cuda.is_available())"
```

## Chạy

```bat
python -m backend.serve --port 8000
```

Mở http://localhost:8000. Lần đầu khởi động, server mất vài phút để tải trọng số OmniVoice và MMS-TTS. Nếu để trống lời đọc của giọng mẫu, server sẽ tải thêm Whisper để tự chép lời.

Server dùng `cuda:0` nếu có GPU và chạy CPU nếu không có. OmniVoice chạy float16 trên GPU. Một số cấu hình có thể đổi bằng biến môi trường, đặt trong cùng cửa sổ, trước khi chạy server. Ví dụ, lệnh dưới đây chọn GPU thứ hai:

```bat
set VONG_DEVICE=cuda:1
```

Danh sách biến môi trường:

- `VONG_MOCK` (`auto`, `1`, `0`)
- `VONG_DEVICE` (mặc định `auto`)
- `VONG_DTYPE` (`float16`, `float32`, `bfloat16`)
- `VONG_CACHE_DIR`
- `VONG_MAX_TEXT_CHARS`
- `VONG_MAX_REF_SECONDS`
- `VONG_MMS_DEVICE`, `VONG_MMS_MODEL` (cho MMS-TTS)

### Chế độ mô phỏng

Chế độ này dùng khi chỉ sửa giao diện và chưa cần mô hình thật. Nó chỉ cần các gói của web server:

```bat
pip install -r requirements.txt
```

```bat
python -m backend.serve --mock --port 8000
```

Engine mô phỏng có cùng tham số và cùng số bước tiến độ như OmniVoice, nhưng trả về âm thanh giả. Các phần khác vẫn chạy thật: upload, thu âm, cache, lịch sử.

## Tính năng

| Yêu cầu | Cách làm |
| --- | --- |
| Giọng mẫu: thu âm hoặc tải file | Tab *Tải file lên* nhận kéo thả và các định dạng m4a, mp3, wav, ogg, flac, aac, webm, opus. Tab *Thu âm* dùng MediaRecorder, hiển thị âm lượng trực tiếp và tự dừng ở 30 giây. Server dùng ffmpeg chuyển mọi file về WAV mono 24 kHz. Tab *Đã lưu* cho dùng lại giọng cũ. |
| Nhập văn bản | Ô văn bản đếm ký tự và số câu sẽ sinh, ước lượng độ dài audio, cho xem trước văn bản sau chuẩn hoá. Phím tắt Ctrl + Enter. |
| Thanh tiến độ | Màn hình dot-matrix trên thiết bị phát cũng là thanh tiến độ. Nó hiện phần trăm, giai đoạn, bước giải mã `k/N` và thời gian còn lại. Server đếm bước bằng forward hook trên OmniVoice: mỗi bước giải mã gọi forward một lần cho cả lô. Tiến độ được đẩy về trình duyệt qua Server-Sent Events, có polling dự phòng. Có thể huỷ giữa chừng. |
| Chỉnh cấu hình | Panel tự sinh từ schema của mô hình. Cấu hình cơ bản gồm `num_step`, `speed`, `guidance_scale`, `language`. Nhóm nâng cao gồm `t_shift`, `position_temperature`, `class_temperature`, `denoise`, `postprocess_output`. Có ba mức cài sẵn: 8, 16 và 32 bước. Nhóm xử lý gồm chuẩn hoá tiếng Việt, tách câu, khoảng nghỉ, rút ngắn khoảng lặng dài, số câu mỗi lô và seed. |
| Cache và tăng tốc | Xem mục bên dưới. |

### Bốn lớp cache

1. **Giọng mẫu**: mỗi file được định danh bằng SHA-256. Tải lại cùng file thì không phải giải mã lại.
2. **Voice prompt**: kết quả của `model.create_voice_clone_prompt()` (acoustic token cùng lời chép) được lưu ra đĩa dạng `.pt` và giữ trong RAM (LRU 16). Những lần sau không phải chạy lại Whisper và audio tokenizer.
3. **Câu đã sinh**: mỗi câu được lưu theo khoá gồm mô hình, giọng, lời mẫu, câu và các tham số ảnh hưởng tới âm thanh. Sửa một câu thì chỉ câu đó được sinh lại.
4. **Kết quả hoàn chỉnh**: nếu nội dung và cấu hình trùng với một lần trước, kết quả được phát ngay mà không cần chạy GPU.

Ngoài cache, server còn tăng tốc theo ba cách. Mô hình chỉ được nạp một lần lúc khởi động. Các câu còn thiếu được sinh theo lô trong một lần gọi `generate()`, và OmniVoice ghép batch cho cả classifier-free guidance. `seed` cố định để kết quả lặp lại được.

Nút *Xoá cache* ở cuối trang xoá lớp 2 đến 4 cùng lịch sử, giữ lại giọng mẫu.

## Giọng mẫu có sẵn

Tab *Có sẵn* có 8 giọng người thật, 4 nữ và 4 nam, lấy từ FLEURS tiếng Việt (Google, CC BY 4.0). Các giọng nằm trong `backend/presets/` và được nạp vào kho giọng khi server khởi động. Mỗi giọng có kèm lời đọc gốc, nên chọn xong là đọc được ngay mà không phải chép lời.

Nhóm chọn các giọng bằng số đo chứ không theo cảm tính. Các số đo gồm:

- cao độ trung vị (pYIN);
- độ biến thiên cao độ, tức độ lệch chuẩn tính bằng bán cung;
- tốc độ nói, tính bằng số âm tiết trên mỗi giây tiếng nói;
- tỉ lệ tiếng nói trên ồn nền, phải từ 25 dB trở lên;
- mức khớp với lời gốc khi Whisper nghe lại, phải có WER dưới 6%.

Số đo của từng giọng ghi trong `backend/presets/presets.json`.

## Chuẩn hoá văn bản tiếng Việt (đề xuất cải tiến)

`normalize_text=True` của OmniVoice dùng WeTextProcessing. Công cụ này nhắm tới tiếng Trung và tiếng Anh, nên đọc sai số và đơn vị trong câu tiếng Việt (thí nghiệm 5 trong notebook). Vì vậy `backend/textnorm_vi.py` viết lại văn bản trước khi đưa vào mô hình. Ví dụ:

```
Nhiệt độ hôm nay là 30°C, độ ẩm 80%, giá vé 15k tại TP.HCM.
-> Nhiệt độ hôm nay là ba mươi độ xê, độ ẩm tám mươi phần trăm, giá vé mười lăm nghìn tại thành phố Hồ Chí Minh.
```

Bộ chuẩn hoá xử lý được:

- số nguyên tới nghìn tỷ, đọc đúng quy tắc *mốt, tư, lăm, linh*;
- số thập phân và dấu chấm phân cách hàng nghìn;
- %, °C, các đơn vị đo và tiền tệ;
- ngày tháng, giờ và khoảng như `2-3`;
- các viết tắt hay gặp.

Chạy `python -m backend.textnorm_vi` để xem ví dụ.

## Khoảng nghỉ chủ động

Có thể viết dấu nghỉ thẳng vào văn bản: `[nghỉ 1.5s]`, `[nghỉ 800ms]`, `[nghỉ 2 giây]`, `[nghỉ 0,5s]`, hoặc `[nghỉ]` cho 1 giây. Nút *Chèn khoảng nghỉ* dưới ô văn bản chèn sẵn `[nghỉ 1s]` tại vị trí con trỏ.

Văn bản được cắt tại dấu nghỉ trước khi chuẩn hoá. Vì vậy "1.5s" không bị đọc thành chữ, và hai câu ở hai bên dấu nghỉ không bao giờ bị gộp làm một. Khi ghép, Vọng bỏ phần lặng mà mô hình tự sinh ở mép hai câu, rồi chèn vào đúng số mili giây được yêu cầu. Kết quả đo được là 1,503 s cho `[nghỉ 1.5s]` và 3,003 s cho `[nghỉ 3s]`. Tuỳ chọn "Rút ngắn khoảng lặng dài" không cắt vào các khoảng nghỉ này.

Đổi độ dài khoảng nghỉ không cần sinh lại audio. Các câu được lấy từ cache rồi ghép lại, mất khoảng 0,01 s. Nếu nhiều dấu nghỉ đứng liền nhau, thời gian được cộng dồn. Dấu nghỉ ở đầu hoặc cuối văn bản tạo khoảng lặng ở đầu hoặc cuối file.

Nhóm cũng đo khoảng nghỉ tự nhiên do dấu câu tạo ra. Phép đo dùng OmniVoice với cùng giọng mẫu, 16 bước, chưa rút ngắn khoảng lặng:

| Ngắt câu | Khoảng nghỉ |
| --- | --- |
| Không có dấu | 140 ms |
| Dấu phẩy | 160 ms |
| Dấu chấm | 380 ms |
| Xuống dòng | 500 ms |
| `...` | 620 ms |

## Khoảng lặng dài giữa câu (lỗi đã sửa)

Khi giọng mẫu được thu ở nơi có tiếng ồn nền và có nhiều chỗ ngắt nghỉ, OmniVoice sinh ra khoảng lặng 3 đến 4 giây giữa các câu. Lỗi này có hai nguyên nhân, và nhóm sửa ở hai chỗ.

**Nguyên nhân thứ nhất là ước lượng độ dài sai.** OmniVoice ước lượng tốc độ nói bằng số chữ của lời mẫu chia cho thời lượng giọng mẫu. Khoảng lặng trong giọng mẫu làm người nói có vẻ chậm hơn thực tế. Mô hình vì thế dự trù audio dài hơn cần thiết, rồi lấp phần thừa bằng khoảng lặng. Để sửa, Vọng rút mọi khoảng lặng trong giọng mẫu xuống tối đa 400 ms, lưu thành `ref_tight.wav`, trước khi mã hoá voice prompt.

**Nguyên nhân thứ hai là ngưỡng cắt lặng cố định.** Bước hậu xử lý của OmniVoice chỉ coi một đoạn là lặng khi nó dưới -50 dBFS. Trong khi đó, tiếng ồn nền mà mô hình chép lại từ giọng mẫu nằm quanh -42 dBFS. Để sửa, `audio.shorten_pauses` dùng ngưỡng thích nghi cho từng câu, đặt ở 30% quãng từ mức ồn nền tới mức tiếng nói. Hàm này coi các đốm âm ngắn và nhỏ như tiếng thở là lặng, nhưng vẫn giữ lại những chữ ngắn được đọc nhỏ.

Với giọng mẫu `test-voice.m4a` dài 17 s và có ồn nền, audio thô giảm từ 12,6 s xuống 9,2 s, kết quả cuối còn 8,7 s. Whisper nghe lại vẫn đủ chữ. Có thể tắt hoặc chỉnh hai bước này ở mục *Xử lý văn bản và hiệu năng*, qua tuỳ chọn "Rút ngắn khoảng lặng dài" và "Khoảng lặng dài nhất".

## Mô hình 2: MMS-TTS

`backend/engines/mms_engine.py` làm giống CLI `mms_tts/cli.py` của nhóm: cùng checkpoint `facebook/mms-tts-vie`, chuẩn hoá Unicode NFC, kiểm tra văn bản có token đọc được, seed cố định và giới hạn số luồng CPU.

MMS-TTS không cần giọng mẫu. Khi chọn mô hình này, giao diện ghi rõ rằng mô hình đọc bằng giọng có sẵn, và nút đọc vẫn chạy dù chưa có giọng mẫu. Có ba tham số riêng: `speaking_rate` chỉnh tốc độ, `noise_scale` chỉnh độ biến thiên của giọng, `noise_scale_duration` chỉnh độ biến thiên của nhịp. Chuẩn hoá tiếng Việt, tách câu, `[nghỉ …]`, cache theo câu và rút ngắn khoảng lặng vẫn hoạt động như với OmniVoice.

MMS-TTS dùng CUDA nếu có, nếu không thì chạy CPU. VITS là mô hình nhẹ nên chạy CPU vẫn đủ nhanh. Thiết bị đổi bằng `VONG_MMS_DEVICE`, checkpoint đổi bằng `VONG_MMS_MODEL`.

Theo phép đo trong [bench/README.md](bench/README.md), MMS-TTS chạy trên CPU đạt RTF 0,10. OmniVoice 16 bước chạy trên GPU đạt RTF 0,95, nhưng clone được giọng và đọc đúng hơn: CER 6,3% so với 10,0% của MMS-TTS. Ví dụ, MMS-TTS đọc "Nhiệt độ" thành "Diệt độ".

### Thêm mô hình khác

Để thêm một mô hình, viết một lớp con của `TTSEngine` trong `backend/engines/base.py`, theo các bước sau:

1. Khai báo `PARAMS`. Giao diện tự vẽ điều khiển và cache tự khoá theo các tham số này.
2. Viết `load()`, `prepare_voice()`, `steps_per_batch()` và `synthesize()`.
3. Gọi `on_step()` trong lúc sinh để thanh tiến độ chạy.
4. Nếu mô hình không dùng giọng mẫu, đặt `needs_voice = False`.

Cuối cùng, đăng ký lớp mới trong `backend/engines/__init__.py`.

## API

| Method | Đường dẫn | Mô tả |
| --- | --- | --- |
| GET | `/api/status` | trạng thái mô hình, thống kê cache, giới hạn |
| GET | `/api/models` | danh sách mô hình và schema tham số |
| GET, POST | `/api/voices` | liệt kê, tải lên giọng mẫu (multipart `file`) |
| GET, DELETE | `/api/voices/{id}`… | audio WAV của giọng, xoá giọng |
| POST | `/api/normalize` | xem trước chuẩn hoá và tách câu |
| POST | `/api/jobs` | tạo job `{engine, voice_id, text, ref_text, params}` |
| GET | `/api/jobs/{id}/events` | tiến độ qua Server-Sent Events |
| POST | `/api/jobs/{id}/cancel` | huỷ |
| GET | `/api/audio/{key}.wav` | file kết quả |
| GET | `/api/history` | các lần đọc gần đây |
| POST | `/api/cache/clear` | xoá cache |

## Giấy phép và đạo đức

Code OmniVoice theo giấy phép Apache 2.0. Trọng số theo CC-BY-NC, nên chỉ được dùng cho nghiên cứu phi thương mại. Chỉ nhân bản giọng của một người khi người đó đồng ý.
