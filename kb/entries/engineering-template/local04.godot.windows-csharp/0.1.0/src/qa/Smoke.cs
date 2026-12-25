using Godot;
using System.Collections.Generic;

// Exercise InputMap, the real scene and its signal in both debug and exported builds.
public partial class Smoke : Node
{
    private Main _main = null!;
    private Label _label = null!;
    private readonly List<int> _signals = new();
    private int _frame;
    private bool _synchronized = true;

    public override void _Ready()
    {
        _main = GetParent<Main>();
        _label = _main.GetNode<Label>("Status");
        _main.confirmed += OnConfirmed;
    }

    public override void _ExitTree() => _main.confirmed -= OnConfirmed;

    private void OnConfirmed(int total)
    {
        _signals.Add(total);
        _synchronized &= _main.ConfirmationCount == total && _label.Text == $"Confirmations: {total}";
    }

    private bool Check(string step, int count, string signals)
    {
        string actual = "[" + string.Join(",", _signals) + "]";
        string text = count == 0 ? "Ready. Press Space or click." : $"Confirmations: {count}";
        bool ok = _main.HasNode("GameMount") && _main.HasSignal("confirmed") &&
                  _main.ConfirmationCount == count && actual == signals && _label.Text == text && _synchronized;
        GD.Print($"[check] {step} total={_main.ConfirmationCount} signals={actual} text={_label.Text}");
        if (!ok)
        {
            GD.Print($"[smoke] failed step={step}");
            SetProcess(false);
            GetTree().Quit(1);
        }
        return ok;
    }

    private static void Space(bool pressed, bool echo = false) =>
        Input.ParseInputEvent(new InputEventKey
        {
            PhysicalKeycode = Key.Space, Keycode = Key.Space, Pressed = pressed, Echo = echo
        });

    public override void _Process(double delta)
    {
        switch (++_frame)
        {
            case 2:
                if (Check("initial", 0, "[]")) Space(true);
                break;
            case 4:
                if (Check("press", 1, "[1]")) Space(true, true);
                break;
            case 6:
                if (Check("hold", 1, "[1]")) Space(false);
                break;
            case 8:
                if (Check("release", 1, "[1]"))
                    Input.ParseInputEvent(new InputEventMouseButton
                    {
                        ButtonIndex = MouseButton.Left, Pressed = true, Position = new Vector2(100, 60)
                    });
                break;
            case 10:
                if (!Check("click", 2, "[1,2]")) return;
                GD.Print("[smoke] passed");
                GetTree().Quit();
                break;
        }
    }
}
