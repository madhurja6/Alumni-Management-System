from django.contrib.messages.storage.base import BaseStorage


class AuthMessageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        storage = getattr(request, "_messages", None)
        if not isinstance(storage, BaseStorage):
            return response

        # Only rewrite queued (unread) messages on this request; don't re-add already-stored ones.
        queued = getattr(storage, "_queued_messages", None)
        if not queued:
            return response

        kept = []
        for msg in queued:
            original = str(msg.message)
            text = original.lower()

            if "signed in as" in text or "successfully signed in" in text:
                username = ""
                if " as " in original:
                    username = original.split(" as ")[-1].strip(" .<>")
                if username and username.lower() != "user":
                    msg.message = f"Successfully logged in as {username}"
                else:
                    msg.message = "Successfully logged in"
            elif "signed out" in text or "logged out" in text:
                msg.message = "You have logged out"

            kept.append(msg)

        storage._queued_messages = kept
        return response
