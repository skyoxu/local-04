using Godot;

// ADR-001. The scene owns the counter; consumers only observe confirmed.
public partial class Main : Node
{
    [Signal] public delegate void confirmedEventHandler(int total);
    public int ConfirmationCount { get; private set; }
    private Label _status = null!;

    public override void _Ready()
    {
        _status = GetNode<Label>("Status");
        GD.Print("[bootstrap] ready");
        if (System.Array.Exists(OS.GetCmdlineUserArgs(), arg => arg == "--self-test"))
            AddChild(new Smoke());
    }

    public override void _UnhandledInput(InputEvent input)
    {
        if (!input.IsActionPressed("project_confirm"))
            return;

        ConfirmationCount++;
        _status.Text = $"Confirmations: {ConfirmationCount}";
        GD.Print($"[input] project_confirm total={ConfirmationCount}");
        EmitSignal(SignalName.confirmed, ConfirmationCount);
        GetViewport().SetInputAsHandled();
    }
}
