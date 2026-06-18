from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):

        from django.contrib.auth import get_user_model

        User = get_user_model()

        if not User.objects.filter(
            email="mugeshwaran418@gmail.com"
        ).exists():

            User.objects.create_superuser(
                email="mugeshwaran418@gmail.com",
                username="mugeshwaran",
                password="Mugesh@123"
            )