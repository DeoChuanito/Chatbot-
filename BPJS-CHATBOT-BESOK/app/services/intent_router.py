from dataclasses import dataclass


@dataclass
class IntentResult:
    intent: str
    answer: str | None = None


def _norm(text: str) -> str:
    q = text.strip().lower()
    cleaned = ''.join(ch if ch.isalnum() or ch.isspace() else ' ' for ch in q)
    return ' '.join(cleaned.split())


def _contains_any(q: str, keys: tuple[str, ...]) -> bool:
    return any(k in q for k in keys)


def detect_intent(text: str) -> IntentResult:
    q = _norm(text)

    if q in {'halo', 'hai', 'hi', 'pagi', 'siang', 'sore', 'malam', 'assalamualaikum', 'hello'}:
        return IntentResult('small_talk')

    # Definisi BPJS (tahan typo/punctuation ringan)
    if ('bpjs' in q and _contains_any(q, ('apa itu', 'itu apa', 'apa sih', 'pengertian', 'jelaskan'))):
        return IntentResult(
            'bpjs_definition',
            'BPJS Kesehatan adalah badan hukum publik yang menyelenggarakan Program Jaminan Kesehatan Nasional (JKN), agar masyarakat mendapat perlindungan pembiayaan layanan kesehatan sesuai ketentuan.',
        )

    # Jenis layanan (bukan lokasi)
    if ('layanan bpjs' in q or ('layanan' in q and 'bpjs' in q)) and _contains_any(q, ('apa saja', 'jenis', 'fitur', 'apa aja')):
        return IntentResult(
            'service_types',
            'Layanan BPJS Kesehatan secara umum meliputi: layanan kesehatan tingkat pertama (FKTP), layanan rujukan tingkat lanjutan (FKRTL), layanan administrasi kepesertaan, perubahan data peserta, informasi & pengaduan, serta layanan digital lewat Mobile JKN/PANDAWA/Care Center 165.',
        )

    # Lokasi/kanal akses
    if (
        ('bpjs' in q and _contains_any(q, ('di mana', 'dimana', 'tempat', 'lokasi', 'kanal')))
        or _contains_any(q, ('layanan bpjs di mana', 'akses bpjs di mana', 'pakai bpjs di mana'))
    ):
        return IntentResult(
            'service_location',
            'Layanan BPJS bisa diakses lewat FKTP terdaftar, FKRTL rujukan, Kantor BPJS Kesehatan, BPJS Keliling, serta kanal digital Mobile JKN/PANDAWA/Care Center 165.',
        )

    if _contains_any(q, ('mau bikin appointment', 'aku mau bikin appointment', 'saya mau bikin appointment', 'mau appointment')):
        return IntentResult(
            'appointment_trigger',
            'Siap bro, untuk booking pakai format ini ya:\n"Booking appointment untuk <nama> dengan <dr. nama> di <faskes> tanggal YYYY-MM-DD jam HH:MM"',
        )

    return IntentResult('rag')
