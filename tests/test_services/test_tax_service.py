import unittest
from unittest.mock import MagicMock, patch
from decimal import Decimal

from domain.value_objects.money import Money
from domain.models.customer import Customer
from domain.value_objects.address import Address 

from services.tax_service import TaxService


class TestTaxService(unittest.TestCase):

    def setUp(self):        
        self.service = TaxService()
        
        self.mock_amount_100 = MagicMock(spec=Money, amount=Decimal("100.00"))

        mock_address_ca = MagicMock(spec=Address, state="CA")
        self.mock_customer_ca = MagicMock(spec=Customer, address=mock_address_ca)
        
        mock_address_ny = MagicMock(spec=Address, state="NY")
        self.mock_customer_ny = MagicMock(spec=Customer, address=mock_address_ny)

        mock_address_fl = MagicMock(spec=Address, state="FL")
        self.mock_customer_fl = MagicMock(spec=Customer, address=mock_address_fl)
        
        mock_address_no_state = MagicMock(spec=Address)
        self.mock_customer_no_state = MagicMock(spec=Customer, address=mock_address_no_state)

    @patch('services.tax_service.Money')
    def test_calculate_tax_ca_customer(self, mock_Money_constructor):
        expected_tax_decimal = Decimal("7.50")
        self.service.calculate_tax(self.mock_customer_ca, self.mock_amount_100)
        
        mock_Money_constructor.assert_called_once_with(expected_tax_decimal)

    @patch('services.tax_service.Money')
    def test_calculate_tax_ny_customer(self, mock_Money_constructor):
        expected_tax_decimal = Decimal("8.80")
        
        self.service.calculate_tax(self.mock_customer_ny, self.mock_amount_100)
        
        mock_Money_constructor.assert_called_once_with(expected_tax_decimal)

    @patch('services.tax_service.Money')
    def test_calculate_tax_unknown_state(self, mock_Money_constructor):
        expected_tax_decimal = Decimal("5.00")
        
        self.service.calculate_tax(self.mock_customer_fl, self.mock_amount_100)
        
        mock_Money_constructor.assert_called_once_with(expected_tax_decimal)

    @patch('services.tax_service.Money')
    def test_calculate_tax_no_state_attr(self, mock_Money_constructor):
        expected_tax_decimal = Decimal("5.00")
        
        self.service.calculate_tax(self.mock_customer_no_state, self.mock_amount_100)
        
        mock_Money_constructor.assert_called_once_with(expected_tax_decimal)

    @patch('services.tax_service.Money')
    def test_calculate_tax_zero_amount(self, mock_Money_constructor):        
        mock_amount_zero = MagicMock(spec=Money, amount=Decimal("0.00"))
        expected_tax_decimal = Decimal("0.00")
        
        self.service.calculate_tax(self.mock_customer_ca, mock_amount_zero)
        
        mock_Money_constructor.assert_called_once_with(expected_tax_decimal)
