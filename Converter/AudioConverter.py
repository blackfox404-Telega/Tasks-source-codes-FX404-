import subprocess, json, os, time, shutil

converted = 0
dir_files = len(os.listdir())
false_pycache = 0

try:
    from colorama import init, Fore, Style
except ModuleNotFoundError:
    print("installing colorama...")
    cmd = ['pip', 'install', 'colorama']
    subprocess.run(cmd, check=True, capture_output=True)
    from colorama import init, Fore, Style

FORMATS = ['.m4a', '.ogg', '.wav']
IGNOR = ['.py', '.txt', '.html', '.db', '.json', '.hjson', '.css', '.zip', 'mp4', '.gif', '.png', '.jpg', '.eptse', '.dat', '.xml', '.part', '.mkv', '.kt', '.conf', '.pdf', '.js', '.gl', '.htmlx', '.jpeg', '.webm']
BITRATE = '192k'
init()
red = Fore.RED
blue = Fore.BLUE
green = Fore.GREEN
reset = Fore.RESET
yellow = Fore.YELLOW
cyan = Fore.CYAN

def metadata(fpath):
    try:
        res = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=bit_rate', '-of', 'json', fpath], capture_output=True, text=True, check=True)
        info = json.loads(res.stdout)
        bit_rate = info.get('format', {}).get('bit_rate', None)
        return {'bit_rate': bit_rate}
    except Exception as err:
        print(f"Error reading {blue}{fpath}{reset}: {red}{err}{reset}")

def convertor(src_path, dst_path, bitrate):
    global converted, false_pycache
    print(f"changing... {green}{src_path}{reset}, bitrate: {red}{bitrate}{reset}")
    converted += 1
    cmd = ['ffmpeg', '-y', '-i', src_path, '-vn', '-ab', bitrate, '-ar', '44100', '-map_metadata', '0', dst_path]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        os.remove(src_path)
        try:
            shutil.rmtree('__pycache__')
        except FileNotFoundError:
            false_pycache += 1
        time.sleep(0.5)
    except subprocess.CalledProcessError as e:
        print(f"Error to convert({red}SP, {src_path}{reset}): {e.stderr.decode()}")

def main():
    global false_pycache
    cdir = os.getcwd()
    print(f"{cyan}scanning path{reset}\n{red}{cdir}{reset}")
    time.sleep(2)
    files = os.listdir(cdir)
    for fname in files:
        lname = fname.lower()
        fpath = os.path.join(cdir, fname)
        if os.path.isfile(fpath):
            ext = os.path.splitext(lname)[1]
            if ext in IGNOR:
                print(f"{blue}{ext} {cyan} skip{reset}\n\nconverted: {converted}/{dir_files}")
                time.sleep(0.2)
            elif ext in FORMATS:
                meta = metadata(fpath)
                bitrate = meta['bit_rate'] if meta and meta['bit_rate'] else None
                if bitrate and bitrate.isdigit():
                    kbps = int(bitrate) // 1000
                    bitrate_str = f"{kbps}k"
                else:
                    bitrate_str = BITRATE
                base_name = os.path.splitext(lname)[0]
                dst_path = os.path.join(cdir, base_name + '.mp3')
                if os.path.exists(dst_path):
                    print(f"{yellow} skip file {dst_path}{reset}\nconverted: {converted}/{dir_files}")
                    time.sleep(0.5)
                else:
                    convertor(fpath, dst_path, bitrate_str)
            elif ext == '.mp3':
                time.sleep(0.5)
                print(f"{yellow}skip file:{reset} {red}mp3 format detected{reset}\nconverted: {converted}/{dir_files}")
                try:
                    shutil.rmtree('__pycache__')
                    print(f"{cyan}__pycache__{blue} deleted{reset}")
                except FileNotFoundError:
                    false_pycache += 1
            else:
                print(f"{red}unsupported format {ext}{reset}\nconverted: {converted}/{dir_files}")
                time.sleep(0.5)

if __name__ == '__main__':
    main()
