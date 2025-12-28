#!/usr/bin/env python3
from django.db import models
import uuid


class Payment(models.Model):
    """
    Stores payment transactions for bookings.
    """
    payment_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    booking_reference = models.CharField(max_length=255)
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        default="Pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.booking_reference
