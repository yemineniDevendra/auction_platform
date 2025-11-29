from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from rest_framework import viewsets, permissions
from rest_framework.exceptions import ValidationError
from .models import User, Auction, Bid, Notification
from .serializers import UserSerializer, AuctionSerializer, BidSerializer

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Auction
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class AuctionViewSet(viewsets.ModelViewSet):
    queryset = Auction.objects.all()
    serializer_class = AuctionSerializer
    # Only logged in users can modify; guests can only read
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        # Automatically set the 'owner' to the current user
        serializer.save(owner=self.request.user)

class BidViewSet(viewsets.ModelViewSet):
    queryset = Bid.objects.all()
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        auction = serializer.validated_data['auction']
        bid_amount = serializer.validated_data['amount']
        user = self.request.user

        # 1. Prevent bidding on your own auction
        if auction.owner == user:
            raise ValidationError("You cannot bid on your own auction!")

        # 2. Check price
        if bid_amount <= auction.current_price:
            raise ValidationError("Bid must be higher than the current price.")

        # 3. Save Bid (assign current user as bidder)
        serializer.save(bidder=user)

        # 4. Update Auction Price
        auction.current_price = bid_amount
        auction.save()
        
def auction_list_view(request):
    # 1. LAZY CLEANUP (Keep this!)
    now = timezone.now()
    Auction.objects.filter(is_active=True, end_datetime__lt=now).update(is_active=False)

    # 2. Get the search term
    query = request.GET.get('q')
    category = request.GET.get('category') # <--- NEW

    # 3. Start with ALL auctions
    auctions = Auction.objects.all().order_by('-is_active', 'end_datetime')

    # 4. Filter if search term exists
    if query:
        # Filter by Title OR Description (icontains means "case-insensitive search")
        from django.db.models import Q
        auctions = auctions.filter(
            Q(title__icontains=query) | Q(description__icontains=query))
        
    if category: # <--- NEW LOGIC
        auctions = auctions.filter(category=category)    

    return render(request, 'api/index.html', {'auctions': auctions})

@login_required
def place_bid_view(request, auction_id):
    if request.method == 'POST':
        auction = Auction.objects.get(id=auction_id)
        
        # 1. Check expiration
        if timezone.now() > auction.end_datetime:
            return redirect('auction-list')

        amount = request.POST.get('amount')
        
        # 2. Verify Bid is higher
        if float(amount) > auction.current_price:
            
            # --- NEW: NOTIFICATION LOGIC ---
            # If there is a current winner, and it's not the person bidding now...
            if auction.winner and auction.winner != request.user:
                Notification.objects.create(
                    recipient=auction.winner,
                    message=f"You were outbid on '{auction.title}'! New price: ${amount}"
                )
            # -------------------------------

            # Update Auction
            auction.current_price = amount
            auction.winner = request.user
            auction.save()
            
            # Create History
            Bid.objects.create(auction=auction, bidder=request.user, amount=amount)
            
    return redirect('auction-list')

def register_view(request):
    if request.method == 'POST':
        # Get data from the form
        u = request.POST.get('username')
        e = request.POST.get('email')
        p = request.POST.get('password')
        
        # Check if user already exists
        if User.objects.filter(username=u).exists():
            return render(request, 'api/register.html', {'error': 'Username already taken'})
            
        # Create the user
        user = User.objects.create_user(username=u, email=e, password=p)
        
        # Log them in immediately
        login(request, user)
        return redirect('auction-list')

    return render(request, 'api/register.html')

def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        
        # Check credentials
        user = authenticate(username=u, password=p)
        
        if user is not None:
            login(request, user)
            return redirect('auction-list')
        else:
            return render(request, 'api/login.html', {'error': 'Invalid username or password'})

    return render(request, 'api/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def create_auction_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        desc = request.POST.get('description')
        price = request.POST.get('starting_price')
        end_time = request.POST.get('end_datetime')
        cat = request.POST.get('category')
        
        # GET THE IMAGE
        image_file = request.FILES.get('image') # <--- NEW

        Auction.objects.create(
            owner=request.user,
            title=title,
            description=desc,
            starting_price=price,
            current_price=price,
            start_datetime=timezone.now(),
            end_datetime=end_time,
            is_active=True,
            category=cat,
            image=image_file # <--- Save it here
            
        )
        
        return redirect('auction-list')

    return render(request, 'api/create_auction.html')

@login_required
def profile_view(request):
    # 1. LAZY CLEANUP: Check for expired auctions right now!
    now = timezone.now()
    # Find active auctions that are past their end time and close them
    Auction.objects.filter(is_active=True, end_datetime__lt=now).update(is_active=False)

    # 2. Get items I am selling
    my_auctions = Auction.objects.filter(owner=request.user)
    
    # 3. Get items I have bid on
    my_bids = Bid.objects.filter(bidder=request.user).select_related('auction').order_by('-created_at')
    
    # 4. Get my notifications
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    
    return render(request, 'api/profile.html', {
        'my_auctions': my_auctions,
        'my_bids': my_bids,
        'notifications': notifications
    })

@login_required
def checkout_view(request, auction_id):
    auction = Auction.objects.get(id=auction_id)
    
    # Security Check: Only the winner can pay!
    if auction.winner != request.user:
        return redirect('auction-list')
        
    if request.method == 'POST':
        # Simulate processing payment...
        # Success!
        auction.is_paid = True
        auction.save()
        
        # Notify the Seller
        Notification.objects.create(
            recipient=auction.owner,
            message=f"PAYMENT RECEIVED: {request.user.username} paid ${auction.current_price} for '{auction.title}'."
        )
        
        return redirect('profile')

    return render(request, 'api/checkout.html', {'auction': auction})