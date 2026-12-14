from PIL import Image
import sys

def dualPixel(top_rgb, bot_rgb):
    r1, g1, b1 = top_rgb
    r2, g2, b2 = bot_rgb
    # Foreground = top half (▀), Background = bottom half
    return f"\033[38;2;{r1};{g1};{b1};48;2;{r2};{g2};{b2}m▀\033[0m"

def main():
    if len(sys.argv) == 3:
        image = sys.argv[1]
        scale = float(sys.argv[2])
    else:
        image = "image.JPG"
        scale = 1
    with Image.open(image) as im:
        im = im.convert("RGB")
        width = int(im.width * scale)
        height = int(im.height * scale)
        
        if height % 2 != 0:
            height -= 1
            
        im = im.resize((width, height), Image.Resampling.NEAREST)
        px = im.load()
        
        for y in range(0, height, 2):
            line = []
            for x in range(width):
                top_pixel = px[x, y]
                bot_pixel = px[x, y + 1]
                line.append(dualPixel(top_pixel, bot_pixel))
            print("".join(line))

if __name__ == "__main__":
    main()