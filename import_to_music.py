import os
import subprocess
import argparse
import sys
import time
import re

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
    name_only = os.path.splitext(filename)[0].lower().replace('-', ' ')
    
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
            orig_name = os.path.splitext(filename)[0]
            if '-' in orig_name:
                artist_part, title_part = orig_name.split('-', 1)
                matched_artist = artist_part.replace('-', ' ')
                matched_title = title_part.replace('-', ' ')
            else:
                matched_artist = "Unknown"
                matched_title = orig_name.replace('-', ' ')

    return matched_artist.title(), matched_title.title()

def import_to_apple_music(directory, album_name):
    target_dir = os.path.abspath(directory)
    if not os.path.isdir(target_dir):
        print(f"Error: {target_dir} is not a directory.")
        sys.exit(1)

    mp3_files = [f for f in os.listdir(target_dir) if f.lower().endswith('.mp3')]
    
    if not mp3_files:
        print("No .mp3 files found to import.")
        return

    print(f"Found {len(mp3_files)} tracks. Grouping into '{album_name}'...")

    for filename in mp3_files:
        file_path = os.path.join(target_dir, filename)
        artist_meta, title_meta = parse_metadata(filename)

        applescript = f'''
        tell application "Music"
            try
                set addedTrack to add (POSIX file "{file_path}")
                if class of addedTrack is list then set addedTrack to item 1 of addedTrack

                repeat 10 times
                    try
                        set name of addedTrack to "{title_meta}"
                        set artist of addedTrack to "{artist_meta}"
                        set album of addedTrack to "{album_name}"
                        set album artist of addedTrack to "Various Artists"
                        set compilation of addedTrack to true
                        set sort artist of addedTrack to ""
                        set sort album artist of addedTrack to ""
                        exit repeat
                    on error
                        delay 0.5
                    end try
                end repeat

                if not (exists user playlist "{album_name}") then
                    make new user playlist with properties {{name:"{album_name}"}}
                end if
                
                set targetPlaylist to playlist "{album_name}"
                if not (exists (some track of targetPlaylist whose database ID is (get database ID of addedTrack))) then
                    duplicate addedTrack to targetPlaylist
                end if
                
                return "SUCCESS"
            on error errMsg
                return "ERROR: " & errMsg
            end try
        end tell
        '''
        
        try:
            result = subprocess.run(['osascript', '-e', applescript], check=True, capture_output=True, text=True)
            status = result.stdout.strip()
            if status == "SUCCESS":
                print(f"✓ Updated: {artist_meta} - {title_meta}")
            else:
                print(f"✗ {filename}: {status}")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error: {e.stderr.strip()}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--album", default="Mix Arabic Music")
    args = parser.parse_args()
    import_to_apple_music(args.directory, args.album)
