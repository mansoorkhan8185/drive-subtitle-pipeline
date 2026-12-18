# Drive videos → Urdu subtitles → MP4

Drive folder layout (create in Google Drive):
- `Jamaat-Videos/inbox`      نئی ویڈیوز یہاں ڈالیں (MP4)
- `Jamaat-Videos/done`       تیار ویڈیوز یہاں آئیں گی
- `Jamaat-Videos/processed`  اصل ویڈیوز یہاں منتقل ہوں گی

Setup (once):
1. Termux یا کمپیوٹر پر rclone لگائیں اور `rclone config` میں Google Drive کا remote بنائیں، نام `gdrive`.
2. کنفیگ کو base64 میں بدلیں: `base64 -w0 ~/.config/rclone/rclone.conf`
3. GitHub ریپو → Settings → Secrets and variables → Actions:
   - Secret `RCLONE_CONF` = اوپر کی base64 لائن
   - Variables `BRAND_TEXT` (مثلاً نام/جماعت) اور `CREDIT_TEXT` (مثلاً "Source: ... (اجازت کے ساتھ)")
4. Actions → "Drive videos to subtitled MP4" → Run workflow سے پہلی بار چلائیں۔

Notes:
- ہر 3 گھنٹے بعد خودکار چلتا ہے، ہر نئی ویڈیو ایک بار ہی پروسیس ہوتی ہے۔
- نتیجہ Drive کے `done` فولڈر اور Actions کے Artifacts دونوں میں ہوتا ہے۔
- اردو متن کی درستگی `WHISPER_MODEL` پر منحصر ہے (small سے بہتر، medium زیادہ وقت لیتا ہے)۔
