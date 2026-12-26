using Godot;
using System.Collections.Generic;
using System.Linq;

// Install as qa/Smoke.cs only in an isolated copy. Never include in release builds.
public partial class Smoke : Node
{
    private readonly List<int> _events = new();
    private readonly List<int> _original = new();

    private void Send(Key code, bool pressed, bool echo = false) =>
        GetViewport().PushInput(new InputEventKey {
            PhysicalKeycode = code, Keycode = code, Pressed = pressed, Echo = echo }, true);

    private void Inputs()
    {
        Send(Key.Space, true);
        Send(Key.Space, false);
        foreach (bool down in new[] {true, false})
            GetViewport().PushInput(new InputEventMouseButton {
                ButtonIndex = MouseButton.Left, Position = new Vector2(100, 60), Pressed = down }, true);
        Send(Key.K, true);
        Send(Key.K, true, true);
        Send(Key.K, false);
    }

    private int _frame;
    private Main _main = null!;
    private Node _mount = null!;
    private SwapCounter _sample = null!;
    private bool _enabled;
    private bool _ok;
    private readonly int[] _expected = {1, 1, 2, 2};

    public override void _Process(double delta)
    {
        if (_frame == 0)
        {
            _main = GetParent<Main>();
            _mount = _main.GetNode("GameMount");
            _sample = new SwapCounter { Receiver = Callable.From<int>(_events.Add) };
            _main.confirmed += _original.Add;
            _enabled = _main.IsProcessingUnhandledInput();
            _main.SetProcessUnhandledInput(false);
            _ok = _enabled;
        }
        int i = _frame / 2;
        bool active = i % 2 == 0;
        if (_frame++ % 2 == 0)
        {
            if (active) _mount.AddChild(_sample);
            else _mount.RemoveChild(_sample);
            return;
        }
        Inputs();
        GD.Print($"[swap] step={i + 1} total={_sample.Total} calls={_events.Count} " +
            $"bound={_sample.Bound} old={_main.ConfirmationCount} old_events={_original.Count}");
        _ok &= _sample.IsInsideTree() == active && _sample.Bound == active;
        _ok &= _sample.Total == _expected[i] && _events.SequenceEqual(Enumerable.Range(1, _expected[i]));
        _ok &= _main.ConfirmationCount == 0 && _original.Count == 0 &&
            _main.GetNode<Label>("Status").Text == "Ready. Press Space or click.";
        if (i + 1 < _expected.Length) return;
        SetProcess(false);
        _sample.Free();
        _main.SetProcessUnhandledInput(_enabled);
        Send(Key.Space, true);
        Send(Key.Space, false);
        _ok &= _original.SequenceEqual(new[] {1}) && _main.ConfirmationCount == 1;
        _main.confirmed -= _original.Add;
        GD.Print(_ok ? "[swap] passed restored=1" : "[swap] failed");
        GetTree().Quit(_ok ? 0 : 1);
    }
}
