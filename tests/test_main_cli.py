import builtins

import mini_piagent.main as main_module


def feed_inputs(monkeypatch, values):
    inputs = iter(values)

    def fake_input(_prompt):
        value = next(inputs)
        if isinstance(value, BaseException):
            raise value
        return value

    monkeypatch.setattr(builtins, "input", fake_input)


def test_main_sends_normal_input_to_agent_then_exits(monkeypatch, capsys):
    calls = []

    monkeypatch.setattr(main_module, "create_client", lambda: "fake-client")
    monkeypatch.setattr(main_module, "create_session", lambda prompt: [{"role": "system", "content": prompt}])
    monkeypatch.setattr(
        main_module,
        "run_once",
        lambda client, messages, question: calls.append((client, messages, question)) or "fake answer",
    )
    feed_inputs(monkeypatch, ["你好", "quit"])

    main_module.main()

    assert len(calls) == 1
    assert calls[0][0] == "fake-client"
    assert calls[0][2] == "你好"
    assert "fake answer" in capsys.readouterr().out


def test_main_skips_empty_input(monkeypatch):
    calls = []

    monkeypatch.setattr(main_module, "create_client", lambda: "fake-client")
    monkeypatch.setattr(main_module, "create_session", lambda prompt: [{"role": "system", "content": prompt}])
    monkeypatch.setattr(
        main_module,
        "run_once",
        lambda client, messages, question: calls.append(question) or "fake answer",
    )
    feed_inputs(monkeypatch, ["", "   ", "你好", "exit"])

    main_module.main()

    assert calls == ["你好"]


def test_main_handles_keyboard_interrupt(monkeypatch, capsys):
    monkeypatch.setattr(main_module, "create_client", lambda: "fake-client")
    monkeypatch.setattr(main_module, "create_session", lambda prompt: [{"role": "system", "content": prompt}])
    monkeypatch.setattr(main_module, "run_once", lambda client, messages, question: "fake answer")
    feed_inputs(monkeypatch, [KeyboardInterrupt()])

    main_module.main()

    assert "已退出" in capsys.readouterr().out
