from django.utils.text import slugify

from apps.blog.models import Post

FIRST_DUPLICATE_SUFFIX = 2

def make_unique_post_slug(title:str) -> str:
    """slug from the title, like in seed: my-post, my post-2, ...."""
    base: str = slugify(title)
    slug: str = base
    suffix: int = FIRST_DUPLICATE_SUFFIX
    while Post.objects.filter(slug=slug).exists():
        slug = f"{base}-{suffix}"
        suffix += 1
    return slug 