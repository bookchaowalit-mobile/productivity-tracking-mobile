# SPEC-001 ติดตามสิ่งที่ดูและอ่าน (TrackIt)

เกณฑ์รับงานของสิ่งที่ใช้อยู่จริง เขียนย้อนหลัง 2026-12-31 จาก `PRODUCT.md` และการทดสอบที่มี ไม่ได้เพิ่มความต้องการใหม่

แอปตัวอย่างของ NativeScript ข้อมูลอยู่ในเครื่อง

## เกณฑ์รับงาน (acceptance criteria)

| ข้อ | ต้องเป็นจริง | พิสูจน์ด้วย |
|---|---|---|
| AC-01 | เพิ่มรายการผ่านหน้าจอแล้วถูกเก็บไว้ | `tests/tracker-view-model.test.ts`: "adds an item through the dialogs and persists it" |
| AC-02 | ความยาวที่ผิดไม่ถูกบันทึกและบอกเหตุผล | `tests/tracker-view-model.test.ts`: "shows the validation error and saves nothing for a bad length" |
| AC-03 | สั่งที่แถวไหนมีผลที่แถวนั้น | `tests/tracker-view-model.test.ts`: "applies row actions to the tapped item: progress, rating, delete" |
| AC-04 | ยังไม่ถึงตอนสุดท้ายไม่แสดง 100% | `tests/tracker.test.ts`: "never shows 100% before the last episode" |
| AC-05 | ข้อมูลในเครื่องเสียแล้วแอปยังเปิดได้ | `tests/tracker-view-model.test.ts`: "starts empty with a hint, and ignores corrupt storage" |
| AC-06 | กรองตามสถานะ หมวด และคำค้น | `tests/tracker.test.ts`: "filters by status, category and query" |

## นอกขอบเขต

การซิงก์กับ productivity-tracking-web
