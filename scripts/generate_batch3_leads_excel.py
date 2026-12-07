"""
Generate Curated Batch 3 Hotel Leads Excel Sheet & Update Next.js hotel leads data
- 100% Unique Hotels/Boutique Stays/Villas/Guesthouses (ZERO Kos-Kosan / Coliving / Junk)
- Guaranteed: 100% Different Phone Numbers & Names from Batch 1 & Batch 2
- Super GG Research-Backed Copywriting (Feedback Hook + OTA 15-25% Loss Aversion + Reciprocity)
- Dual WhatsApp Action Links per Row: Link WA 1 (First Touch) & Link WA 2 (Follow-Up H+2)
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import json
import re
import urllib.parse
import os

INPUT_XLSX = 'listing.xlsx'
BATCH1_XLSX = 'BATCH_1_100_LEADS_HOTEL_LUXURY_PITCH_PROSPEK.xlsx'
BATCH2_XLSX = 'BATCH_2_100_LEADS_HOTEL_LUXURY_PITCH_PROSPEK.xlsx'
OUTPUT_XLSX = 'BATCH_3_LEADS_HOTEL_LUXURY_PITCH_PROSPEK.xlsx'
JSON_DATA_PATH = 'src/data/hotelsLeads.json'

# 1. Load Batch 1 & Batch 2 to strictly exclude all previously used phones & names
used_phones = set()
used_names = set()

for batch_file in [BATCH1_XLSX, BATCH2_XLSX]:
    wb = openpyxl.load_workbook(batch_file, data_only=True)
    ws = wb.active
    for r in range(4, ws.max_row + 1):
        name = ws.cell(row=r, column=2).value
        phone = ws.cell(row=r, column=5).value
        if phone:
            clean = re.sub(r'[^0-9]', '', str(phone))
            if clean.startswith('62'):
                clean = '0' + clean[2:]
            used_phones.add(clean)
        if name:
            used_names.add(name.strip().lower())

print(f"Loaded previous batches: {len(used_phones)} unique phones, {len(used_names)} unique names.")

# 2. Curate remaining genuine hospitality leads from listing.xlsx
wb_in = openpyxl.load_workbook(INPUT_XLSX, read_only=True)
s_in = wb_in['Hotel & Penginapan']

blacklist = [
    'kost', 'kos', 'kosan', 'coliving', 'co-living', 'rukita', 'cove',
    'kontrakan', 'asrama', 'dormitory', 'dorm', 'boarding', 'student',
    'kamar sewa', 'sewa kamar', 'backpackers', 'backpacker', 'hostel',
    'capsule', 'kapsul', 'catering', 'sekolah', 'bimbel', 'bimbingan', 'learning center',
    'homestay', 'home stay', 'pondok', 'mess', 'wisma', 'reddoorz', 'oyo', 'airy',
    "d'paragon", 'dparagon', 'bobopod', 'bobobox', 'wisata', 'taman',
    'kamar', 'ostel', 'djuragan', 'warung', 'kantin', 'bengkel', 'laundry',
    'the great asia africa', 'cluster harris', 'guest house 555 nki', 'dreaminn',
    'losmen', 'share house', 'co-stay', 'redpartner', 'bali puspa', 'budi luhur',
    'v billiard', "onted's room apartemen kalibata city", 'scbd guest house',
    'bulanan', 'koas', 'myfamilyfirma', 'sewa harian & bulanan',
    'servis hp', 'sewa rumah', 'penginapan harian murah'
]

exact_bad_names = {'guest house', 'sfc'}
bad_jenis = {'Asrama Sekolah', 'Asrama Pelajar', 'Kost', 'Tujuan Wisata', 'Rumah Pondokan', 'Pondok'}
bad_phones = {'08041112479', '081190087829'}

curated_b3 = []
seen_phones = set(used_phones)
seen_names = set(used_names)
seen_slugs = set()

if os.path.exists(JSON_DATA_PATH):
    with open(JSON_DATA_PATH, 'r', encoding='utf-8') as f:
        existing_json = json.load(f)
    for sl in existing_json.keys():
        seen_slugs.add(sl.lower())

for row in s_in.iter_rows(values_only=True, min_row=2):
    no, name, klaster, jenis, telp, wa, kota, prov, rating, ulasan, alamat, kampus, kantor, web, gmaps = row[:15]
    if not name:
        continue
    name_str = str(name).strip()
    name_lower = name_str.lower()

    if name_lower in exact_bad_names:
        continue
    if any(b in name_lower for b in blacklist):
        continue
    if jenis in bad_jenis:
        continue

    clean_phone = re.sub(r'[^0-9]', '', str(telp or ''))
    if clean_phone.startswith('62'):
        clean_phone = '0' + clean_phone[2:]
    if not (clean_phone.startswith('08') and len(clean_phone) in range(10, 14)):
        continue
    if clean_phone in bad_phones:
        continue

    if clean_phone in seen_phones or name_lower in seen_names:
        continue
    seen_phones.add(clean_phone)
    seen_names.add(name_lower)

    ulasan_num = ulasan if isinstance(ulasan, (int, float)) else 0
    rating_num = rating if isinstance(rating, (int, float)) else 4.5

    slug = re.sub(r'[^a-z0-9]+', '-', name_lower).strip('-')
    if not slug or slug in seen_slugs:
        slug = f"{slug}-{clean_phone[-4:]}"
    seen_slugs.add(slug)

    if len(clean_phone) == 11:
        phone_display = f"{clean_phone[:4]}-{clean_phone[4:7]}-{clean_phone[7:]}"
    elif len(clean_phone) == 12:
        phone_display = f"{clean_phone[:4]}-{clean_phone[4:8]}-{clean_phone[8:]}"
    elif len(clean_phone) == 13:
        phone_display = f"{clean_phone[:4]}-{clean_phone[4:9]}-{clean_phone[9:]}"
    else:
        phone_display = clean_phone

    curated_b3.append({
        'slug': slug,
        'name': name_str,
        'jenis': jenis,
        'kota': kota or 'Jakarta',
        'prov': prov or 'Indonesia',
        'rating': round(float(rating_num), 1),
        'ulasan': int(ulasan_num),
        'phone': telp,
        'clean_phone': clean_phone,
        'phone_display': phone_display,
        'alamat': alamat or f"{kota}, Indonesia"
    })

curated_b3.sort(key=lambda x: x['ulasan'], reverse=True)
print(f"Selected {len(curated_b3)} unique, clean hospitality leads for Batch 3!")

# 3. Update src/data/hotelsLeads.json retaining Batch 1 + Batch 2 + adding Batch 3
with open(JSON_DATA_PATH, 'r', encoding='utf-8') as f:
    hotels_json_dict = json.load(f)

for h in curated_b3:
    clean_p = '62' + h['clean_phone'][1:]
    hotels_json_dict[h['slug']] = {
        'slug': h['slug'],
        'name': h['name'],
        'phone': h['phone_display'],
        'clean_phone': clean_p,
        'wa_link': f"https://wa.me/{clean_p}",
        'city': h['kota'],
        'province': h['prov'],
        'rating': h['rating'],
        'reviews': h['ulasan'],
        'address': h['alamat']
    }

with open(JSON_DATA_PATH, 'w', encoding='utf-8') as f:
    json.dump(hotels_json_dict, f, ensure_ascii=False, indent=2)
print(f"Updated {JSON_DATA_PATH} with {len(hotels_json_dict)} total live profiles (Batch 1 + Batch 2 + Batch 3).")

# 4. Build Excel Workbook for Batch 3 with Dual WA Links
wb_out = openpyxl.Workbook()
ws = wb_out.active
ws.title = "Leads Hotel Batch 3 (Dual WA)"

navy_header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
regular_font = Font(name="Calibri", size=10, color="1E293B")
bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
link_font = Font(name="Calibri", size=10, color="0284C7", underline="single")
wa1_link_font = Font(name="Calibri", size=10, bold=True, color="047857", underline="single")
wa2_link_font = Font(name="Calibri", size=10, bold=True, color="B45309", underline="single")

thin_gray_border = Border(
    left=Side(style='thin', color='E2E8F0'),
    right=Side(style='thin', color='E2E8F0'),
    top=Side(style='thin', color='E2E8F0'),
    bottom=Side(style='thin', color='E2E8F0')
)

status_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
status_font = Font(name="Calibri", size=10, bold=True, color="92400E")

# Title Banner Row (A1:M1)
ws.merge_cells("A1:M1")
title_cell = ws["A1"]
title_cell.value = f"DATABASE {len(curated_b3)} LEADS HOTEL & BOUTIQUE STAY — BATCH 3 (SUPER GG COPY + DUAL WA LINK: FIRST TOUCH & FOLLOW-UP)"
title_cell.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
title_cell.fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
title_cell.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 36

# Subtitle Info Row (A2:M2)
ws.merge_cells("A2:M2")
sub_cell = ws["A2"]
sub_cell.value = "100% Nomor & Properti Baru (Zero Overlap Batch 1 & 2 | Bebas Kos-Kosan) | Pesan 1: Feedback Hook + Loss Aversion OTA 15-25% | Pesan 2: Follow-Up H+2"
sub_cell.font = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
sub_cell.fill = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
sub_cell.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[2].height = 24

headers = [
    "No",
    "Nama Hotel / Prospek",
    "Kota",
    "Rating & Ulasan Google",
    "WhatsApp Hotel (Prospek)",
    "Link Demo Website (Direct Vercel)",
    "Pesan WA 1 — First Touch (Super GG)",
    "Link WA 1 (Kirim Pesan Pertama ➜)",
    "Pesan WA 2 — Follow-Up H+2",
    "Link WA 2 (Kirim Follow-Up ➜)",
    "Alamat Lengkap",
    "Status Follow-up",
    "Catatan"
]

ws.row_dimensions[3].height = 30
for col_idx, header_title in enumerate(headers, 1):
    cell = ws.cell(row=3, column=col_idx)
    cell.value = header_title
    cell.font = header_font
    cell.fill = navy_header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = thin_gray_border

for idx, h in enumerate(curated_b3, 1):
    row_num = idx + 3
    demo_url = f"https://hotel-demo-web-two.vercel.app/p/{h['slug']}"
    rating_line = f"{h['rating']}⭐ dari {h['ulasan']} ulasan" if h['ulasan'] > 0 else f"{h['rating']}⭐ di Google Maps"

    # Pesan WA 1: Research-backed Super GG (Varian A - Ego & Feedback Hook + OTA 15-25% Loss Aversion + Direct Link)
    pesan_wa_1 = (
        f"Halo tim manajemen {h['name']}, salam kenal. Saya lihat rating {h['name']} di Google Maps bagus sekali ({rating_line}).\n\n"
        f"Kebetulan tim kami lagi bikin konsep website reservasi langsung khusus untuk properti pilihan di {h['kota']}, "
        f"supaya tamu yang cari di Google bisa booking langsung via WA ({h['phone_display']}) tanpa kena potong komisi OTA 15–25%.\n\n"
        f"Saya sudah buatkan preview live-nya khusus buat {h['name']} di sini:\n"
        f"{demo_url}\n\n"
        f"Boleh minta feedback-nya sebentar, Pak/Bu? Kira-kira tampilannya sudah cocok dengan konsep {h['name']} atau ada yang perlu kami sesuaikan?"
    )

    # Pesan WA 2: Follow-Up H+2 (Low-friction bump + reminder link + polite opt-out)
    pesan_wa_2 = (
        f"Halo tim {h['name']}, izin follow-up singkat pesan sebelumnya ya 🙏\n\n"
        f"Link preview website direct booking khusus {h['name']} masih aktif di sini kalau belum sempat dibuka:\n"
        f"{demo_url}\n\n"
        f"Kalau kebetulan belum butuh saat ini, kabari saja ya Pak/Bu biar saya tidak mengganggu. Terima kasih!"
    )

    clean_target_wa = '62' + h['clean_phone'][1:]
    direct_url_1 = f"https://api.whatsapp.com/send?phone={clean_target_wa}&text={urllib.parse.quote(pesan_wa_1)}"
    direct_url_2 = f"https://api.whatsapp.com/send?phone={clean_target_wa}&text={urllib.parse.quote(pesan_wa_2)}"

    # Populate cells
    c1 = ws.cell(row=row_num, column=1, value=idx)
    c1.alignment = Alignment(horizontal="center", vertical="center")
    c1.font = regular_font
    c1.border = thin_gray_border

    c2 = ws.cell(row=row_num, column=2, value=h['name'])
    c2.alignment = Alignment(horizontal="left", vertical="center")
    c2.font = bold_font
    c2.border = thin_gray_border

    c3 = ws.cell(row=row_num, column=3, value=h['kota'])
    c3.alignment = Alignment(horizontal="center", vertical="center")
    c3.font = regular_font
    c3.border = thin_gray_border

    c4 = ws.cell(row=row_num, column=4, value=f"⭐ {h['rating']} ({h['ulasan']} ulasan)")
    c4.alignment = Alignment(horizontal="center", vertical="center")
    c4.font = regular_font
    c4.border = thin_gray_border

    c5 = ws.cell(row=row_num, column=5, value=h['phone_display'])
    c5.alignment = Alignment(horizontal="center", vertical="center")
    c5.font = regular_font
    c5.border = thin_gray_border

    c6 = ws.cell(row=row_num, column=6, value=demo_url)
    c6.hyperlink = demo_url
    c6.alignment = Alignment(horizontal="left", vertical="center")
    c6.font = link_font
    c6.border = thin_gray_border

    c7 = ws.cell(row=row_num, column=7, value=pesan_wa_1)
    c7.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    c7.font = regular_font
    c7.border = thin_gray_border

    c8 = ws.cell(row=row_num, column=8, value="Kirim WA 1 (First Touch) ➜")
    c8.hyperlink = direct_url_1
    c8.alignment = Alignment(horizontal="center", vertical="center")
    c8.font = wa1_link_font
    c8.border = thin_gray_border

    c9 = ws.cell(row=row_num, column=9, value=pesan_wa_2)
    c9.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    c9.font = regular_font
    c9.border = thin_gray_border

    c10 = ws.cell(row=row_num, column=10, value="Kirim WA 2 (Follow-Up) ➜")
    c10.hyperlink = direct_url_2
    c10.alignment = Alignment(horizontal="center", vertical="center")
    c10.font = wa2_link_font
    c10.border = thin_gray_border

    c11 = ws.cell(row=row_num, column=11, value=h['alamat'])
    c11.alignment = Alignment(horizontal="left", vertical="center")
    c11.font = regular_font
    c11.border = thin_gray_border

    c12 = ws.cell(row=row_num, column=12, value="Belum Dihubungi")
    c12.alignment = Alignment(horizontal="center", vertical="center")
    c12.font = status_font
    c12.fill = status_fill
    c12.border = thin_gray_border

    c13 = ws.cell(row=row_num, column=13, value="")
    c13.alignment = Alignment(horizontal="left", vertical="center")
    c13.font = regular_font
    c13.border = thin_gray_border

    ws.row_dimensions[row_num].height = 52

column_widths = {
    1: 6,    # No
    2: 32,   # Nama Hotel
    3: 16,   # Kota
    4: 22,   # Rating & Ulasan
    5: 20,   # WhatsApp
    6: 44,   # Link Demo
    7: 62,   # Pesan WA 1
    8: 26,   # Link WA 1
    9: 52,   # Pesan WA 2
    10: 25,  # Link WA 2
    11: 48,  # Alamat
    12: 18,  # Status
    13: 20   # Catatan
}

for col_idx, width in column_widths.items():
    ws.column_dimensions[get_column_letter(col_idx)].width = width

ws.freeze_panes = "A4"
wb_out.save(OUTPUT_XLSX)
print(f"Successfully generated Batch 3 workbook: {OUTPUT_XLSX}")
