using Godot;

// Attach under GameMount after assigning Source. Never write the scene counter.
public partial class CounterView : Label
{
    public Main Source { get; set; } = null!;
    public int Deliveries { get; private set; }
    public int Entries { get; private set; }
    public int Exits { get; private set; }
    public bool Synchronized { get; private set; } = true;

    private Callable _listener;
    public bool Attached => Source.IsConnected(Main.SignalName.confirmed, _listener);

    public override void _EnterTree()
    {
        Entries++;
        Text = Source.ConfirmationCount.ToString();
        _listener = Callable.From<int>(OnConfirmed);
        Source.Connect(Main.SignalName.confirmed, _listener);
    }

    public override void _ExitTree()
    {
        if (GodotObject.IsInstanceValid(Source) && Attached)
            Source.Disconnect(Main.SignalName.confirmed, _listener);
        Exits++;
    }

    private void OnConfirmed(int total)
    {
        Deliveries++;
        Text = total.ToString();
        Synchronized &= Source.ConfirmationCount == total &&
            Source.GetNode<Label>("Status").Text == $"Confirmations: {total}";
    }
}
