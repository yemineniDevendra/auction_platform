from django.contrib import admin
from .models import User, Auction, Bid, Notification

# 1. Custom Setup for Auctions
class AuctionAdmin(admin.ModelAdmin):
    # These are the columns you will see in the list
    list_display = ('id', 'title', 'owner', 'current_price', 'winner', 'is_active', 'is_paid', 'end_datetime')
    
    # Add filters on the right side
    list_filter = ('is_active', 'is_paid', 'category')
    
    # Add a search bar
    search_fields = ('title', 'owner__username', 'winner__username')

# 2. Custom Setup for Bids (Optional, but helpful)
class BidAdmin(admin.ModelAdmin):
    list_display = ('id', 'auction', 'bidder', 'amount', 'created_at')
    list_filter = ('auction',)

# Register the models with their new settings
admin.site.register(User)
admin.site.register(Auction, AuctionAdmin)
admin.site.register(Bid, BidAdmin)
admin.site.register(Notification)