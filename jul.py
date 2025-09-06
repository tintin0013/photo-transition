import cv2
import numpy as np
import os
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from moviepy.audio.io.AudioFileClip import AudioFileClip

# === CONFIG ===
image1_path = "/Users/arnaudpinatel/Desktop/bibiche/photo1.jpg"
image2_path = "/Users/arnaudpinatel/Desktop/bibiche/photo2.jpg"
audio_path = "/Users/arnaudpinatel/Desktop/bibiche/musique.mp3"
output_path = "/Users/arnaudpinatel/Desktop/bibiche/video_finale.mp4"

fps = 24
snap_time = 22                  # coup sec à 22s
black_start = 0
gray_start = 6                  # début transition noir -> gris
blur_start = 12                 # début apparition photo très floue
hold_first_image = 1          # durée première photo après snap
switch_interval_post_snap = 0.4 # alternance rapide après hold

# === Vérification des fichiers ===
for path in [image1_path, image2_path, audio_path]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Fichier introuvable : {path}")

# === Charger les images ===
img1 = cv2.imread(image1_path)
img2 = cv2.imread(image2_path)
img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))

# === Charger l'audio ===
audio = AudioFileClip(audio_path)
duration = audio.duration

# === Génération des frames ===
frames = []
black = np.zeros_like(img1)
gray_light = np.full_like(img1, 206)  # couleur [cecece]

for t in np.linspace(0, duration, int(duration * fps)):
    if t < gray_start:
        # Noir total
        frame = black
    elif gray_start <= t < blur_start:
        # Transition noir → gris [000000] -> [cecece]
        alpha = (t - gray_start) / (blur_start - gray_start)
        frame = cv2.addWeighted(black, 1 - alpha, gray_light, alpha, 0)
    elif blur_start <= t < snap_time:
        # Photo très floue qui s'éclaircit progressivement
        progress = (t - blur_start) / (snap_time - blur_start)
        # flou très fort au début (max 101)
        ksize = int(101 * (1 - progress))  # 101 → super flou, 0 → nette
        if ksize % 2 == 0:
            ksize += 1
        blurred = cv2.GaussianBlur(img1, (max(ksize, 1), max(ksize, 1)), 0)
        # éclaircissement progressif depuis gris
        frame = cv2.addWeighted(gray_light, 1 - progress, blurred, progress, 0)
    elif snap_time <= t < snap_time + hold_first_image:
        # Première photo nette fixe après snap
        frame = img1
    else:
        # Alternance rapide après hold_first_image
        elapsed = t - (snap_time + hold_first_image)
        if int(elapsed / switch_interval_post_snap) % 2 == 0:
            frame = img1
        else:
            frame = img2

    frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).astype("uint8"))

# === Création de la vidéo ===
video_clip = ImageSequenceClip(frames, fps=fps)
video_clip = video_clip.with_audio(audio)

# === Export ===
video_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
print(f"✅ Vidéo exportée : {output_path}")