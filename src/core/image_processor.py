from PIL import Image, ImageFilter, ImageEnhance, ImageOps


class ImageProcessor:
    """Traitements d'images avec Pillow."""

    @staticmethod
    def resize_image(image, width, height):
        return image.resize((width, height), Image.LANCZOS)

    @staticmethod
    def crop_image(image, box):
        """box = (left, top, right, bottom)"""
        return image.crop(box)

    @staticmethod
    def rotate_image(image, degrees):
        return image.rotate(degrees, expand=True)

    @staticmethod
    def to_grayscale(image):
        return ImageOps.grayscale(image).convert("RGB")

    @staticmethod
    def apply_blur(image):
        return image.filter(ImageFilter.GaussianBlur(radius=2))

    @staticmethod
    def apply_sharpen(image):
        return image.filter(ImageFilter.SHARPEN)

    @staticmethod
    def adjust_contrast(image, factor=1.5):
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)

    @staticmethod
    def adjust_brightness(image, factor=1.3):
        enhancer = ImageEnhance.Brightness(image)
        return enhancer.enhance(factor)

    @staticmethod
    def invert_colors(image):
        if image.mode == "RGBA":
            r, g, b, a = image.split()
            rgb = Image.merge("RGB", (r, g, b))
            inverted = ImageOps.invert(rgb)
            ir, ig, ib = inverted.split()
            return Image.merge("RGBA", (ir, ig, ib, a))
        return ImageOps.invert(image.convert("RGB"))

    @staticmethod
    def autocontrast(image):
        if image.mode == "RGBA":
            image = image.convert("RGB")
        return ImageOps.autocontrast(image)

    @staticmethod
    def apply_filter(image, filter_name):
        """Applique un filtre par nom."""
        filters = {
            "gris": ImageProcessor.to_grayscale,
            "flou": ImageProcessor.apply_blur,
            "nettete": ImageProcessor.apply_sharpen,
            "contraste": ImageProcessor.adjust_contrast,
            "luminosite": ImageProcessor.adjust_brightness,
            "inversion": ImageProcessor.invert_colors,
            "autocontraste": ImageProcessor.autocontrast,
        }
        func = filters.get(filter_name)
        if func:
            return func(image)
        return image
