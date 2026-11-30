from rest_framework.pagination import PageNumberPagination

POSTS_PAGE_SIZE = 10

class PostPagination(PageNumberPagination):
    page_size = POSTS_PAGE_SIZE