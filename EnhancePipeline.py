import time
import requests
from io import BytesIO
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from Config import HF_API_KEY

MODELS = [
    "black-forest-labs/FLUX.1-schnell",
    "stabilityai/stable-diffusion-xl-base-1.0",
    "stable-diffusion-v1-5/stable-diffusion-v1-5"
]

HEADERS = {
    "Authorization": f"Bearer {HF_API_KEY}",
    "Accept": "image/png"
}


def generate_image(prompt):

    payload = {
        "inputs": prompt
    }

    for model in MODELS:

        url = f"https://router.huggingface.co/hf-inference/models/{model}"

        for _ in range(3):

            response = requests.post(
                url,
                headers=HEADERS,
                json=payload,
                timeout=120
            )

            content_type = response.headers.get("content-type", "").lower()

            if response.status_code == 503:

                try:
                    wait = response.json().get("estimated_time", 5)
                except:
                    wait = 5

                print(f"Model loading...waiting {wait} seconds")
                time.sleep(wait + 1)
                continue

            if response.status_code == 200:

                return Image.open(BytesIO(response.content)).convert("RGB")

    raise Exception("Unable to generate image.")


####################################################
# Theme Filters
####################################################

def fantasy_theme(img):

    img = ImageEnhance.Color(img).enhance(2.0)
    img = ImageEnhance.Contrast(img).enhance(1.4)
    img = ImageEnhance.Sharpness(img).enhance(1.5)

    return img.filter(ImageFilter.DETAIL)


def cyberpunk_theme(img):

    img = ImageEnhance.Color(img).enhance(2.5)
    img = ImageEnhance.Contrast(img).enhance(1.8)
    img = ImageEnhance.Brightness(img).enhance(1.15)

    img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)

    return img


def vintage_theme(img):

    gray = ImageOps.grayscale(img)

    sepia = ImageOps.colorize(
        gray,
        "#704214",
        "#F5DEB3"
    )

    sepia = ImageEnhance.Contrast(sepia).enhance(1.1)

    return sepia


def noir_theme(img):

    img = ImageOps.grayscale(img)

    img = ImageEnhance.Contrast(img).enhance(2)

    return img


####################################################
# Image Enhancement Pipeline
####################################################

def process_image(image, theme):

    image = ImageEnhance.Sharpness(image).enhance(1.3)
    image = ImageEnhance.Contrast(image).enhance(1.2)

    if theme == "fantasy":
        return fantasy_theme(image)

    elif theme == "cyberpunk":
        return cyberpunk_theme(image)

    elif theme == "vintage":
        return vintage_theme(image)

    elif theme == "noir":
        return noir_theme(image)

    else:
        return image


####################################################
# Main Program
####################################################

def main():

    print("=" * 60)
    print("AI Image Generation and Enhancement Pipeline")
    print("=" * 60)

    while True:

        prompt = input("\nDescribe your image ('exit' to quit): ")

        if prompt.lower() == "exit":
            break

        print("\nAvailable Themes")
        print("1. Fantasy")
        print("2. Cyberpunk")
        print("3. Vintage")
        print("4. Noir")

        choice = input("Choose a theme: ").lower()

        try:

            print("\nGenerating image...")
            image = generate_image(prompt)

            print("Applying enhancement pipeline...")
            final_image = process_image(image, choice)

            final_image.show()

            save = input("\nSave image? (yes/no): ").lower()

            if save == "yes":

                filename = input("Filename: ")

                final_image.save(f"{filename}.png")

                print("Image saved successfully!")

        except Exception as e:
            print(e)


if __name__ == "__main__":
    main()