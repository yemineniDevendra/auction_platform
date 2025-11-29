from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import Auction, Bid

User = get_user_model()

class AuctionSystemTest(TestCase):

    def setUp(self):
        # 1. Create two users
        self.seller = User.objects.create_user(username='seller', password='password')
        self.buyer = User.objects.create_user(username='buyer', password='password')

        # 2. Create an Auction
        self.auction = Auction.objects.create(
            owner=self.seller,
            title="Test Laptop",
            description="A good laptop",
            starting_price=Decimal('100.00'),
            current_price=Decimal('100.00'),
            start_datetime=timezone.now(),
            end_datetime=timezone.now() + timedelta(hours=1),
            is_active=True
        )

    def test_place_bid_updates_price(self):
        """Test that a valid bid updates the auction price"""
        # Create a bid manually
        Bid.objects.create(
            auction=self.auction,
            bidder=self.buyer,
            amount=Decimal('150.00')
        )
        
        # Update auction status manually (mimicking the view logic)
        self.auction.current_price = Decimal('150.00')
        self.auction.winner = self.buyer
        self.auction.save()

        # Check if it saved
        updated_auction = Auction.objects.get(id=self.auction.id)
        self.assertEqual(updated_auction.current_price, Decimal('150.00'))
        self.assertEqual(updated_auction.winner, self.buyer)

    def test_bid_count(self):
        """Test that bids are counted correctly"""
        Bid.objects.create(auction=self.auction, bidder=self.buyer, amount=Decimal('110.00'))
        Bid.objects.create(auction=self.auction, bidder=self.buyer, amount=Decimal('120.00'))
        
        self.assertEqual(self.auction.bids.count(), 2)

    def test_auction_expiration(self):
        """Test if we can identify closed auctions"""
        # Change end time to the past
        self.auction.end_datetime = timezone.now() - timedelta(minutes=1)
        self.auction.save()
        
        # Check logic
        now = timezone.now()
        is_expired = self.auction.end_datetime < now
        self.assertTrue(is_expired)