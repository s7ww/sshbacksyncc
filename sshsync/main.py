import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font
import subprocess
import hashlib
import os
import threading

SSH_PORT = 22
HASH_FILE = "/home/sww/local_hashes.sha256"


def generate_file_hashes(directory, output_file, log_widget):
    log_widget.insert(tk.END, f"Generating hashes for {directory}...\n")
    with open(output_file, 'w') as out:
        for root_dir, _, files in os.walk(directory):
            for file in files:
                filepath = os.path.join(root_dir, file)
                try:
                    sha256 = hashlib.sha256()
                    with open(filepath, 'rb') as f:
                        for chunk in iter(lambda: f.read(8192), b''):
                            sha256.update(chunk)
                    out.write(f"{sha256.hexdigest()}  {filepath}\n")
                except Exception as e:
                    log_widget.insert(tk.END, f"Failed to hash {filepath}: {e}\n")


def run_rsync(src, dest, password, log_widget, root, progress_bar):
    rsync_command = [
        "sshpass", "-p", password,
        "rsync", "-avz", "--delete", "--progress",
        "-e", f"ssh -p {SSH_PORT}",
        src, dest
    ]
    log_widget.insert(tk.END, f"Running rsync: {' '.join(rsync_command)}\n")
    progress_bar.start(10)

    try:
        result = subprocess.run(rsync_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        log_widget.insert(tk.END, result.stdout + "\n")
        log_widget.insert(tk.END, "Backup completed via rsync.\n")
    except subprocess.CalledProcessError as e:
        log_widget.insert(tk.END, f"Rsync failed: {e.stderr}\n")
    except Exception as e:
        log_widget.insert(tk.END, f"Error during rsync: {e}\n")
    finally:
        progress_bar.stop()
        progress_bar['value'] = 100
        root.update_idletasks()


def main():
    global src_entry, user_entry, ip_entry, dest_entry, password_entry
    global ping_status_label, progress_bar, status_label, log_text, root

    # GUI Setup
    root = tk.Tk()
    root.title("SyncSSH Backup Tool")
    root.geometry("700x550")

    bold_font = font.Font(size=10, weight='bold')

    input_frame = tk.Frame(root, padx=10, pady=10)
    input_frame.pack(padx=10, pady=10, anchor='w')

    tk.Label(input_frame, text="Source Folder:", font=bold_font).grid(row=0, column=0, sticky='e', pady=5)
    src_entry = tk.Entry(input_frame, width=50)
    src_entry.grid(row=0, column=1, pady=5)
    tk.Button(input_frame, text="Browse", command=choose_source_folder).grid(row=0, column=2, padx=5, pady=5)

    tk.Label(input_frame, text="Destination Username:", font=bold_font).grid(row=1, column=0, sticky='e', pady=5)
    user_entry = tk.Entry(input_frame, width=40)
    user_entry.insert(0, "kali")
    user_entry.grid(row=1, column=1, pady=5)

    tk.Label(input_frame, text="Destination IP:", font=bold_font).grid(row=2, column=0, sticky='e', pady=5)
    ip_entry = tk.Entry(input_frame, width=40)
    ip_entry.insert(0, "192.168.29.173")
    ip_entry.grid(row=2, column=1, pady=5)

    tk.Button(input_frame, text="Ping Check", command=ping_check).grid(row=2, column=2, padx=5, pady=5)
    ping_status_label = tk.Label(input_frame, text="", font=bold_font)
    ping_status_label.grid(row=2, column=3, padx=5)

    tk.Label(input_frame, text="Destination Folder Path:", font=bold_font).grid(row=3, column=0, sticky='e', pady=5)
    dest_entry = tk.Entry(input_frame, width=50)
    dest_entry.insert(0, "/home/kali/Desktop/rsync_receieve")
    dest_entry.grid(row=3, column=1, pady=5)

    tk.Label(input_frame, text="SSH Password:", font=bold_font).grid(row=4, column=0, sticky='e', pady=5)
    password_entry = tk.Entry(input_frame, width=40, show="*")
    password_entry.grid(row=4, column=1, pady=5)

    tk.Button(root, text="Start Backup", command=start_backup, bg="#4CAF50", fg="white", font=bold_font).pack(pady=10)

    progress_bar = ttk.Progressbar(root, mode='determinate', length=600)
    progress_bar.pack(padx=10, pady=5)

    status_label = tk.Label(root, text="", font=bold_font)
    status_label.pack(pady=5)

    log_text = tk.Text(root, height=15, width=80, bg="#f0f0f0")
    log_text.pack(padx=10, pady=10)

    root.mainloop()


def choose_source_folder():
    folder = filedialog.askdirectory()
    if folder:
        src_entry.delete(0, tk.END)
        src_entry.insert(0, folder)


def ping_check():
    ip = ip_entry.get()
    response = os.system(f"ping -c 1 {ip} > /dev/null 2>&1")
    if response == 0:
        ping_status_label.config(text="Connected ✅")
    else:
        ping_status_label.config(text="Not Reachable ❌")


def start_backup():
    src_dir = src_entry.get()
    username = user_entry.get()
    ip = ip_entry.get()
    dest_folder = dest_entry.get()
    password = password_entry.get()
    destination = f"{username}@{ip}:{dest_folder}"

    log_text.delete(1.0, tk.END)
    status_label.config(text="Syncing files......")
    progress_bar['value'] = 0
    progress_bar.start()

    generate_file_hashes(src_dir, HASH_FILE, log_text)
    progress_bar.stop()

    threading.Thread(target=run_rsync, args=(src_dir, destination, password, log_text, root, progress_bar)).start()


if __name__ == "__main__":
    main()
