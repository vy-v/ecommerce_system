import unittest
from unittest.mock import MagicMock, patch
from decimal import Decimal

from domain.value_objects.money import Money
from domain.enums.payment_type import PaymentType
from services.payment_service import PaymentService


class TestPaymentService(unittest.TestCase):

    def setUp(self):
        self.service = PaymentService()
        self.total_due = Money(Decimal("100.00"), "USD")

    @patch('services.payment_service.print')
    def test_valid_credit_card(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.CREDIT_CARD.value,
            "card_number": "1234567812345678",
            "amount": 100.00
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertTrue(result)
        mock_print.assert_not_called()

    @patch('services.payment_service.print')
    def test_valid_paypal(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.PAYPAL.value,
            "email": "test@paypal.com",
            "amount": 100.00
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertTrue(result)
        mock_print.assert_not_called()

    @patch('services.payment_service.print')
    def test_validoverpayment(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.CREDIT_CARD.value,
            "card_number": "1234567812345678",
            "amount": 101.00  
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertTrue(result)
        mock_print.assert_not_called()

    @patch('services.payment_service.print')
    def test_invalid_info(self, mock_print):
        payment_info = {"valid": False}
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertFalse(result)
        mock_print.assert_called_once_with("Payment failed - invalid payment info")

    @patch('services.payment_service.print')
    def test_credit_card_short_number(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.CREDIT_CARD.value,
            "card_number": "12345",  
            "amount": 100.00
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertFalse(result)
        mock_print.assert_called_once_with("Invalid card number")

    @patch('services.payment_service.print')
    def test_paypal_no_email(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.PAYPAL.value,
            "amount": 100.00
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertFalse(result)
        mock_print.assert_called_once_with("PayPal email required")

    @patch('services.payment_service.print')
    def test_insufficient_amount(self, mock_print):
        payment_info = {
            "valid": True,
            "type": PaymentType.CREDIT_CARD.value,
            "card_number": "1234567812345678",
            "amount": 99.99 
        }
        
        result = self.service.validate_payment(payment_info, self.total_due)
        
        self.assertFalse(result)
        mock_print.assert_called_once_with("Insufficient payment amount")

