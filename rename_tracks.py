import argparse
import re
from pathlib import Path

from util import iter_mp3_files, resolve_directory

# Expanded list of known artists for better detection
KNOWN_ARTISTS = [
    "marwan moussa", "amr diab", "maher zain", "saint levant", 
    "ali loka", "lege cy", "marwan pablo", "tamer hosny", 
    "m town mafia", "various artists", "massar egbar", 
    "mohammed assaf", "fadel chaker", "dana salah", 
    "ed sheeran", "ens o jam", "hassan el shafie", 
    "iyad rimawi", "morshedy group", "sami yusuf", "abu ft yousra",
    "lege-cy", "lege cy", "tul8te", "ahmed saad", "nancy ajram",
    "sherine", "hamaki", "tamer ashour", "ramy sabry", "assala",
    "mahmoud el esseily", "saad lamjarred", "elissa", "bahaa sultan",
    "ramy gamal", "fares karam", "wael kfoury", "ziad bourji",
    "nassif zeytoun", "hussain al jassmi", "husain al jassmi", "abu",
    "akram hosny", "ruby", "hamza namira", "muslim", "bigsam",
    "siilawy", "wegz", "afroto", "cairokee", "shakira", "enrique iglesias",
    "celine dion", "c-line dion", "rihanna", "sia", "indila",
    "alexandra stan", "arash", "pitbull", "jennifer lopez",
    "taoufik", "riltim", "xezzo", "mer b", "ömer bükülmezoğlu",
    "amjad jomaa", "ayed", "aziz maraka", "bessan ismail",
    "chaama", "eljoee", "dharia", "dystinct", "elyanna",
    "farid", "hamidshax", "houda", "huda al fahad", "humood",
    "ishtar", "jannat", "joe ashkar", "khaled", "lamis kan",
    "lazaro", "lele", "liviu hodor", "luis fonsi", "medhat saleh",
    "melhem zein", "mohammed saeed", "mohombi", "mostafa abo sriea",
    "muad", "nasser", "nawal", "nina sky", "pavo", "pousi",
    "rachid Taha", "ragheb alama", "rahma mohsen", "ramy ayach",
    "sabren elnegily", "safe adam", "saif nabeel", "saleem salem",
    "shabjdeed", "shahyn", "sharmoofers", "shehab", "shireen abdul wahab",
    "slyver", "stan walker", "sting", "tameem youness", "tamiga",
    "tres veces latio", "tzanca uraganu", "wael jassar", "walid awad",
    "whitney houston", "yara", "zaho", "zeyne", "nadine tayseer",
    "bahaa sultan", "أميرة عيد", "بهاء سلطان", "حسن الشافعي",
    "أحمد سعد", "عمرو دياب", "نانسي عجرم", "شيرين", "حماقي",
    "تامر حسني", "تامر عاشور", "رامي صبري", "أصالة", "محمود العسيلي",
    "سعد لمجرد", "إليسا", "بهاء سلطان", "حمزة نمرة", "مسلم",
    "ويجز", "عفروتو", "كايروكي", "حسين الجسمي", "وائل كفوري",
    "ناصيف زيتون", "فضل شاكر", "أكرم حسني", "روبي", "بشار",
    "شارموفرز", "شاهين", "نوال", "أبو", "عبير نعمة"
]

def clean_filename(filename, remove_arabic=True, lowercase=True):
    path = Path(filename)
    name = path.stem
    ext = path.suffix
    if ext.lower() != '.mp3':
        return None

    track_prefix = ""
    track_match = re.match(r"^\s*(\d+)\s*[-–—:]\s*(.+)$", name)
    if track_match:
        track_number, name = track_match.groups()
        track_prefix = f"{int(track_number):02d}-"

    suffixes = [
        r'\(Official Music Video\)', r'\(Official Audio\)', r'\(Official Video\)',
        r'\(Lyrics\)', r'\(Lyric Video\)', r'\[Official Music Video\]',
        r'\[Official Audio\]', r'\[Official Video\]', r'\[Lyrics\]',
        r'\[Lyric Video\]', r'Music Video', r'Official Audio', r'Video Clip',
        r'\(فيديو كليب\)', r'الكليب الرسمي', r'Official Music Video', r'Lyrics Video'
    ]
    for suffix in suffixes:
        name = re.sub(suffix, '', name, flags=re.IGNORECASE)

    name = re.sub(r'\[[a-zA-Z0-9_-]{11}\]', '', name)
    
    if remove_arabic:
        arabic_pattern = re.compile(
            r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+'
        )
        name = arabic_pattern.sub('', name)

    if lowercase:
        name = name.lower()

    if remove_arabic:
        name = re.sub(r'[^a-zA-Z0-9]', '-', name)
    else:
        name = re.sub(r'[^\w\d]', '-', name)
    
    name = re.sub(r'-+', '-', name).strip('-')

    final_name = f"{track_prefix}{name}" if name else track_prefix.rstrip("-")
    return (final_name + ext.lower()) if final_name else None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--keep-arabic", action="store_true")
    parser.add_argument("--no-lowercase", action="store_false", dest="lowercase")
    parser.set_defaults(lowercase=True)
    
    args = parser.parse_args()
    target_dir = resolve_directory(args.directory)
    
    files = iter_mp3_files(target_dir)
    for file_path in files:
        new_name = clean_filename(file_path.name, not args.keep_arabic, args.lowercase)
        if new_name and file_path.name != new_name:
            if args.dry_run:
                print(f"Would rename: {file_path.name} -> {new_name}")
            else:
                new_path = file_path.with_name(new_name)
                if new_path.exists() and str(file_path).lower() != str(new_path).lower():
                    continue
                file_path.rename(new_path)
                print(f"Renamed: {file_path.name} -> {new_name}")

if __name__ == "__main__":
    main()
