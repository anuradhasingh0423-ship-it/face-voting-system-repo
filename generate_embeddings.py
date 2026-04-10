import os
import numpy as np
import pandas as pd
from deepface import DeepFace

DATA_DIR = "data/registered_faces"
VOTERS_FILE = "voters.csv"

if not os.path.exists(VOTERS_FILE):
    print("❌ voters.csv not found!")
    exit()

    
voters_df = pd.read_csv(VOTERS_FILE)

# ---- 2. Load VGG-Face ONCE (VERY IMPORTANT) ----
print("⚡ Loading VGG-Face model once...")
VGG_MODEL = DeepFace.build_model("VGG-Face")
print("✔ Model loaded.\n")

# ---- 3. Process each voter ----
for idx, row in voters_df.iterrows():
    photo_file = row.get("PHOTO")

    if not photo_file or not isinstance(photo_file, str):
        continue

    img_path = os.path.join(DATA_DIR, photo_file)
    emb_path = img_path.replace(".jpg", ".npy")

    # ---- 4. Check image exists ----
    if not os.path.exists(img_path):
        print(f"❌ Image missing: {img_path}")
        continue

    # ---- 5. Force regeneration if corrupt/missing ----
    regenerate = False
    if not os.path.exists(emb_path):
        regenerate = True
    else:
        try:
            np.load(emb_path)
        except:
            print(f"⚠ Corrupt embedding detected — regenerating for {photo_file}")
            regenerate = True

    if not regenerate:
        print(f"✔ Embedding already exists: {os.path.basename(emb_path)}")
        continue

    # ---- 6. Generate embedding ----
    try:
        print(f"⚙ Creating embedding for → {photo_file}")

        emb_obj = DeepFace.represent(
            img_path=img_path,
            model_name="VGG-Face",
            model=VGG_MODEL,         # 💥 IMPORTANT: reuse loaded model
            enforce_detection=False
        )
        embedding = np.array(emb_obj[0]["embedding"]).reshape(1, -1)
        embedding = embedding / np.linalg.norm(embedding)

        # ---- 7. Save embedding ----
        np.save(emb_path, embedding)
        print(f"✔ Saved: {os.path.basename(emb_path)}\n")
    
    except Exception as e:
        print(f"❌ Failed for {photo_file}: {e}\n")
