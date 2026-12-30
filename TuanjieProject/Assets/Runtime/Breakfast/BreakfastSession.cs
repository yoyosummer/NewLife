namespace NewLife.Breakfast
{
    public enum Spot { None, Counter, Notice, Table }
    public enum Page { Street, Offer, Paid, Hiring, Meal, Finished }

    // A single morning, independent of scene geometry and input devices.
    public sealed class BreakfastSession
    {
        public int Price { get; }
        public int Cash { get; private set; }
        public int Buns { get; private set; }
        public int Eaten { get; private set; }
        public Page Current { get; private set; }
        public bool IsOpen => Current != Page.Street;
        public bool CanConfirm => (Current == Page.Offer && Cash >= Price) ||
                                  (Current == Page.Meal && Buns > 0);

        public BreakfastSession(int cash, int price)
        {
            if (cash < 0) throw new System.ArgumentOutOfRangeException(nameof(cash));
            if (price <= 0) throw new System.ArgumentOutOfRangeException(nameof(price));
            Cash = cash;
            Price = price;
        }

        public void Open(Spot spot)
        {
            if (IsOpen) return;
            switch (spot)
            {
                case Spot.Counter: Current = Page.Offer; break;
                case Spot.Notice: Current = Page.Hiring; break;
                case Spot.Table: Current = Page.Meal; break;
            }
        }

        public void Close() => Current = Page.Street;

        public bool Confirm()
        {
            if (!CanConfirm) return false;
            if (Current == Page.Offer)
            {
                Cash -= Price;
                Buns++;
                Current = Page.Paid;
            }
            else
            {
                Buns--;
                Eaten++;
                Current = Page.Finished;
            }
            return true;
        }
    }
}
