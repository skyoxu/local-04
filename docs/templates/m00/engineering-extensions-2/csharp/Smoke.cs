using Godot;
using System.Collections.Generic;
using System.Linq;

// Temporary copy only. Use the existing --self-test entry and compile list.
public partial class Smoke : Node
{
    private Main _main = null!;
    private Node _mount = null!;
    private CounterView _view = null!;
    private readonly List<int> _signals = new();
    private bool _idle;
    private int _frame;

    public override void _Ready()
    {
        _main = GetParent<Main>();
        _mount = _main.GetNode("GameMount");
        _idle = OS.GetCmdlineUserArgs().Contains("--idle-control");
        _view = new CounterView { Source = _main, MouseFilter = Control.MouseFilterEnum.Ignore };
        _main.confirmed += Observe;
        _mount.AddChild(_view);
    }

    private void Observe(int total) => _signals.Add(total);

    public override void _ExitTree()
    {
        _main.confirmed -= Observe;
        if (GodotObject.IsInstanceValid(_view) && !_view.IsInsideTree()) _view.Free();
    }

    private bool Check(string step, int total, int calls, int shown, int entries, int exits)
    {
        if (_idle) total = calls = shown = 0;
        string expected = total == 0 ? "Ready. Press Space or click." : $"Confirmations: {total}";
        GD.Print($"[extension] {step} total={_main.ConfirmationCount} signals=[{string.Join(",", _signals)}] " +
            $"view={_view.Text} deliveries={_view.Deliveries} entries={_view.Entries} exits={_view.Exits}");
        bool ok = _main.ConfirmationCount == total && _signals.SequenceEqual(Enumerable.Range(1, total))
            && _main.GetNode<Label>("Status").Text == expected && _view.Synchronized
            && _view.Text == shown.ToString() && _view.Deliveries == calls
            && _view.Entries == entries && _view.Exits == exits
            && _view.Attached == (entries > exits);
        if (!ok)
        {
            GD.Print($"[extension] failed step={step}");
            SetProcess(false);
            GetTree().Quit(1);
        }
        return ok;
    }

    private void Space(bool pressed, bool echo = false)
    {
        if (!_idle) Input.ParseInputEvent(new InputEventKey {
            Keycode = Key.Space, PhysicalKeycode = Key.Space, Pressed = pressed, Echo = echo });
    }

    public override void _Process(double delta)
    {
        switch (++_frame)
        {
            case 2:
                if (Check("initial", 0, 0, 0, 1, 0)) Space(true);
                break;
            case 4:
                if (Check("press", 1, 1, 1, 1, 0)) Space(true, true);
                break;
            case 6:
                if (Check("echo", 1, 1, 1, 1, 0)) Space(false);
                break;
            case 8:
                if (Check("release", 1, 1, 1, 1, 0) && !_idle)
                    Input.ParseInputEvent(new InputEventMouseButton {
                        ButtonIndex = MouseButton.Left, Pressed = true, Position = new Vector2(100, 60) });
                break;
            case 10:
                if (Check("click", 2, 2, 2, 1, 0)) _mount.RemoveChild(_view);
                break;
            case 12:
                if (Check("exit", 2, 2, 2, 1, 1)) Space(true);
                break;
            case 14:
                if (!Check("detached", 3, 2, 2, 1, 1)) return;
                _mount.AddChild(_view);
                Space(false);
                break;
            case 16:
                if (Check("reenter", 3, 2, 3, 2, 1)) Space(true);
                break;
            case 18:
                if (Check("once", 4, 3, 4, 2, 1)) _mount.RemoveChild(_view);
                break;
            case 20:
                if (!Check("final", 4, 3, 4, 2, 2)) return;
                GD.Print("[extension] passed frames=20 mode=" + (_idle ? "idle" : "input"));
                GetTree().Quit();
                break;
        }
    }
}
