import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from util import iter_mp3_files, resolve_directory


def escape_applescript_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def infer_album_name(directory: Path) -> str:
    return directory.name


def resolve_cover_art_path(directory: Path) -> Path | None:
    for candidate in ("cover.jpg", "cover.jpeg", "cover.png"):
        cover_path = directory / candidate
        if cover_path.is_file():
            return cover_path

    return None


def resolve_artwork_picture_type(cover_art_path: Path) -> str | None:
    suffix = cover_art_path.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        return "JPEG picture"
    if suffix == ".png":
        return "PNG picture"

    return None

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
    "rachid taha", "ragheb alama", "rahma mohsen", "ramy ayach",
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

def parse_metadata(filename):
    stem = os.path.splitext(filename)[0]
    cleaned_stem = re.sub(r"^\s*\d+\s*-\s*", "", stem)
    name_only = cleaned_stem.lower().replace('-', ' ')
    
    # Check if name is predominantly Arabic
    is_arabic = bool(re.search(r'[\u0600-\u06FF]', name_only))
    
    matched_artist = ""
    matched_title = ""
    
    for artist in KNOWN_ARTISTS:
        if name_only.startswith(artist.lower()):
            matched_artist = artist
            matched_title = name_only[len(artist):].strip()
            break
    else:
        # If it's Arabic and not in KNOWN_ARTISTS, handle specially
        if is_arabic:
            # Try splitting by common Arabic separators
            parts = re.split(r'[-\s]', name_only)
            if len(parts) >= 2:
                matched_artist = parts[0]
                matched_title = " ".join(parts[1:])
            else:
                matched_artist = "Arabic Artist"
                matched_title = name_only
        else:
            orig_name = cleaned_stem
            if '-' in orig_name:
                artist_part, title_part = orig_name.split('-', 1)
                matched_artist = artist_part.replace('-', ' ')
                matched_title = title_part.replace('-', ' ')
            else:
                matched_artist = ""
                matched_title = orig_name.replace('-', ' ')

    return matched_artist.title(), matched_title.title()

def import_to_apple_music(directory, album_name=None, dry_run=False):
    target_dir = resolve_directory(directory)
    if not target_dir.is_dir():
        print(f"Error: {target_dir} is not a directory.")
        sys.exit(1)

    resolved_album_name = album_name or infer_album_name(target_dir)
    cover_art_path = resolve_cover_art_path(target_dir)
    artwork_picture_type = (
        resolve_artwork_picture_type(cover_art_path) if cover_art_path is not None else None
    )

    mp3_files = iter_mp3_files(target_dir)
    
    if not mp3_files:
        print("No .mp3 files found to import.")
        return

    print(f"Found {len(mp3_files)} tracks. Grouping into '{resolved_album_name}'...")

    for file_path in mp3_files:
        artist_meta, title_meta = parse_metadata(file_path.name)
        escaped_file_path = escape_applescript_string(str(file_path))
        escaped_album_name = escape_applescript_string(resolved_album_name)

        if dry_run:
            artist_display = artist_meta or "<keep existing artist>"
            title_display = title_meta or "<keep existing title>"
            cover_display = str(cover_art_path) if cover_art_path is not None else "<none>"
            print(
                f"Would import: {file_path.name} | "
                f"title={title_display} | artist={artist_display} | "
                f"album={resolved_album_name} | cover={cover_display}"
            )
            continue

        applescript_metadata_lines = [
            f'set album of addedTrack to "{escaped_album_name}"',
            'set album artist of addedTrack to "Various Artists"',
            'set compilation of addedTrack to true',
            'set sort artist of addedTrack to ""',
            'set sort album artist of addedTrack to ""',
        ]

        if title_meta:
            applescript_metadata_lines.insert(
                0,
                f'set name of addedTrack to "{escape_applescript_string(title_meta)}"',
            )

        if artist_meta:
            artist_line_index = 1 if title_meta else 0
            applescript_metadata_lines.insert(
                artist_line_index,
                f'set artist of addedTrack to "{escape_applescript_string(artist_meta)}"',
            )

        if cover_art_path is not None and artwork_picture_type is not None:
            escaped_cover_art_path = escape_applescript_string(str(cover_art_path))
            applescript_metadata_lines.extend(
                [
                    f'set artworkFile to POSIX file "{escaped_cover_art_path}"',
                    'if (count of artworks of addedTrack) is 0 then',
                    '    make new artwork at end of artworks of addedTrack',
                    'end if',
                    (
                        'set data of artwork 1 of addedTrack to '
                        f'(read artworkFile as {artwork_picture_type})'
                    ),
                ]
            )

        applescript_metadata = "\n                        ".join(applescript_metadata_lines)
        playlist_duplicate_check = (
            "if not (exists (some track of targetPlaylist whose database ID is "
            "(get database ID of addedTrack))) then"
        )

        applescript = f'''
        tell application "Music"
            try
                set addedTrack to add (POSIX file "{escaped_file_path}")
                if class of addedTrack is list then set addedTrack to item 1 of addedTrack

                repeat 10 times
                    try
                        {applescript_metadata}
                        exit repeat
                    on error
                        delay 0.5
                    end try
                end repeat

                if not (exists user playlist "{escaped_album_name}") then
                    make new user playlist with properties {{name:"{escaped_album_name}"}}
                end if
                
                set targetPlaylist to playlist "{escaped_album_name}"
                {playlist_duplicate_check}
                    duplicate addedTrack to targetPlaylist
                end if
                
                return "SUCCESS"
            on error errMsg
                return "ERROR: " & errMsg
            end try
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                check=True,
                capture_output=True,
                text=True,
            )
            status = result.stdout.strip()
            if status == "SUCCESS":
                print(f"✓ Updated: {artist_meta} - {title_meta}")
            else:
                print(f"✗ {file_path.name}: {status}")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error: {e.stderr.strip()}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument(
        "--album",
        default=None,
        help="Album name to write to imported tracks. Defaults to the folder name.",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    import_to_apple_music(args.directory, args.album, args.dry_run)
