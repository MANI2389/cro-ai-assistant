import cv2
from transformers import pipeline

captioner = pipeline(
    "image-to-text",
    model="Salesforce/blip-image-captioning-base"
)

def see_camera():

    cap = cv2.VideoCapture(0)

    ret, frame = cap.read()

    cap.release()

    if not ret:
        return "bro camera open aagala"

    image_path = "capture.jpg"

    cv2.imwrite(image_path, frame)

    result = captioner(image_path)

    return result[0]["generated_text"]