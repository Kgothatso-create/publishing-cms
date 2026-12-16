from django.core.exceptions import ValidationError
from django.db import transaction

from people.models import User


class OnboardingService:
    """
    Service responsible for orchestrating user onboarding.

    Responsibilities:
    - Transaction management
    - User persistence
    - Onboarding status transitions
    """

    @classmethod
    @transaction.atomic
    def save(cls, user_form):
        """Create or update a user using an already validated form."""
        user = user_form.save()

        user.onboarding_status = cls._determine_status(user)
        user.save(update_fields=["onboarding_status"])

        return user

    @classmethod
    @transaction.atomic
    def complete_onboarding(cls, user):
        """Explicit onboarding completion action."""
        if not cls._can_complete(user):
            raise ValidationError(
                "Onboarding requirements have not been met."
            )

        user.onboarding_status = User.OnboardingStatus.COMPLETED
        user.save(update_fields=["onboarding_status"])

        return user

    @classmethod
    def _determine_status(cls, user):
        """Determine onboarding status after saving."""
        if cls._is_user_complete(user):
            return User.OnboardingStatus.IN_PROGRESS

        return User.OnboardingStatus.NOT_STARTED

    @classmethod
    def _is_user_complete(cls, user):
        """Check required user fields."""
        return all([
            user.first_name,
            user.last_name,
            user.email,
        ])

    @classmethod
    def _can_complete(cls, user):
        """Validate user requirements before completion."""
        return cls._is_user_complete(user)
