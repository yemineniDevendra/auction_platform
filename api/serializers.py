from rest_framework import serializers
from .models import User, Auction, Bid

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class AuctionSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username') # <--- Display name only

    class Meta:
        model = Auction
        fields = '__all__'
        # These fields cannot be edited by the user
        read_only_fields = ['current_price', 'owner', 'created_at']

class BidSerializer(serializers.ModelSerializer):
    bidder = serializers.ReadOnlyField(source='bidder.username') # <--- Display name only

    class Meta:
        model = Bid
        fields = '__all__'
        read_only_fields = ['bidder', 'created_at']

    def validate(self, data):
        auction = data['auction']
        if data['amount'] <= auction.current_price:
            raise serializers.ValidationError("Your bid must be higher than the current price.")
        return data