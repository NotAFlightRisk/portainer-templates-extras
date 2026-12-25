"""Every app's compose.yml as it is, for anyone who just runs Docker Compose"""


def files(apps):
    return {f"{app.slug}/compose.yml": app.compose_text for app in apps}
