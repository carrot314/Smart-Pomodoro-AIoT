import django_filters

from accounts.models import User


class UserFilter(django_filters.FilterSet):
    user_id = django_filters.CharFilter(lookup_expr = 'icontains')
    username = django_filters.CharFilter(lookup_expr = 'icontains')
    email = django_filters.CharFilter(lookup_expr = 'icontains')

    class Meta:
        model = User
        fields = [
            'username',
            'user_id',
            'email',
            ]