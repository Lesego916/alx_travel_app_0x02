#!/usr/bin/env python3
import os
import requests
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Payment


CHAPA_SECRET_KEY = os.getenv("CHAPA_SECRET_KEY")
CHAPA_INIT_URL = "https://api.chapa.co/v1/transaction/initialize"
CHAPA_VERIFY_URL = "https://api.chapa.co/v1/transaction/verify/"


@api_view(["POST"])
def initiate_payment(request):
    """
    Initiate payment with Chapa API.
    """
    data = request.data
    headers = {
        "Authorization": f"Bearer {CHAPA_SECRET_KEY}"
    }

    response = requests.post(
        CHAPA_INIT_URL,
        json=data,
        headers=headers
    )

    if response.status_code == 200:
        res_data = response.json()
        Payment.objects.create(
            booking_reference=data.get("tx_ref"),
            transaction_id=res_data.get("data", {}).get("tx_ref"),
            amount=data.get("amount"),
            status="Pending"
        )
        return Response(res_data, status=status.HTTP_200_OK)

    return Response(
        {"error": "Payment initiation failed"},
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(["GET"])
def verify_payment(request, tx_ref):
    """
    Verify payment status with Chapa.
    """
    headers = {
        "Authorization": f"Bearer {CHAPA_SECRET_KEY}"
    }

    response = requests.get(
        f"{CHAPA_VERIFY_URL}{tx_ref}",
        headers=headers
    )

    if response.status_code == 200:
        payment = Payment.objects.filter(
            transaction_id=tx_ref
        ).first()

        if payment:
            payment.status = "Completed"
            payment.save()

        return Response(response.json(), status=status.HTTP_200_OK)

    return Response(
        {"error": "Verification failed"},
        status=status.HTTP_400_BAD_REQUEST
    )
