using Godot;

// M00 disposable example. The same instance can be mounted again.
public partial class SwapCounter : Node
{
    [Signal] public delegate void AwardedEventHandler(int value);
    public int Total { get; private set; }
    public Callable Receiver { get; set; }
    public bool Bound => IsConnected(SignalName.Awarded, Receiver);

    public override void _EnterTree()
    {
        Connect(SignalName.Awarded, Receiver);
        SetProcessUnhandledInput(true);
    }
    public override void _ExitTree()
    {
        SetProcessUnhandledInput(false);
        Disconnect(SignalName.Awarded, Receiver);
    }

    public override void _UnhandledInput(InputEvent input)
    {
        if (input is not InputEventKey { PhysicalKeycode: Key.K, Pressed: true, Echo: false })
            return;
        EmitSignal(SignalName.Awarded, ++Total);
        GetViewport().SetInputAsHandled();
    }
}
