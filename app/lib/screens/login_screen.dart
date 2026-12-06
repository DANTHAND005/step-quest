import 'package:flutter/material.dart';

import '../api.dart';
import '../run_intro.dart';
import 'home_screen.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key, required this.api});

  final Api api;

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _form = GlobalKey<FormState>();
  final _username = TextEditingController();
  final _password = TextEditingController();

  bool _signingUp = false;
  bool _busy = false;
  bool _bypassBusy = false;
  bool _showPassword = false;
  String? _error;

  @override
  void dispose() {
    _username.dispose();
    _password.dispose();
    super.dispose();
  }

  Future<void> _bypass() async {
    setState(() {
      _bypassBusy = true;
      _error = null;
    });
    try {
      await widget.api.login(widget.api.server, 'sophia', 'stepquest-sophia');
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => HomeScreen(api: widget.api)),
      );
    } on ApiError catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.message;
        _bypassBusy = false;
      });
    }
  }

  Future<void> _submit() async {
    if (!_form.currentState!.validate()) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final submit = _signingUp ? widget.api.signup : widget.api.login;
      await submit(widget.api.server, _username.text, _password.text);
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => HomeScreen(api: widget.api)),
      );
    } on ApiError catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.message;
        _busy = false;
      });
    }
  }

  InputDecoration _field(String label, IconData icon,
          {String? helper, Widget? suffix}) =>
      InputDecoration(
        labelText: label,
        helperText: helper,
        prefixIcon: Icon(icon),
        suffixIcon: suffix,
      );

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final colors = Theme.of(context).colorScheme;

    return Scaffold(
      body: SafeArea(
        child: RunIntro(
          child: Card(
            clipBehavior: Clip.antiAlias,
            child: SingleChildScrollView(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Container(
                    color: colors.primaryContainer,
                    padding: const EdgeInsets.fromLTRB(24, 24, 24, 24),
                    child: DefaultTextStyle.merge(
                      style: TextStyle(color: colors.onPrimaryContainer),
                      textAlign: TextAlign.center,
                      child: Column(
                        children: [
                          SizedBox(
                            height: runSlot,
                            child: MediaQuery.disableAnimationsOf(context)
                                ? Icon(Icons.directions_walk,
                                    size: 56, color: colors.primary)
                                : null,
                          ),
                          const SizedBox(height: 8),
                          Semantics(
                            header: true,
                            child: Text(
                              'Step Quest',
                              style: text.headlineLarge
                                  ?.copyWith(fontWeight: FontWeight.w800),
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text('Every 1,000 steps earns 60 coins.',
                              style: text.bodyLarge),
                        ],
                      ),
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.all(24),
                    child: Form(
                      key: _form,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(
                            _signingUp ? 'Create your account' : 'Welcome back',
                            style: text.titleLarge,
                          ),
                          const SizedBox(height: 16),
                          TextFormField(
                            controller: _username,
                            autocorrect: false,
                            autofillHints: const [AutofillHints.username],
                            textInputAction: TextInputAction.next,
                            decoration: _field(
                              'Username',
                              Icons.person_outline,
                              helper:
                                  _signingUp ? 'Letters, numbers, or _' : null,
                            ),
                            validator: (v) => (v ?? '').trim().isEmpty
                                ? 'Enter your username'
                                : null,
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _password,
                            obscureText: !_showPassword,
                            autofillHints: const [AutofillHints.password],
                            onFieldSubmitted: (_) => _submit(),
                            decoration: _field(
                              'Password',
                              Icons.lock_outline,
                              helper:
                                  _signingUp ? 'At least 8 characters' : null,
                              suffix: IconButton(
                                icon: Icon(
                                  _showPassword
                                      ? Icons.visibility_off
                                      : Icons.visibility,
                                ),
                                tooltip: _showPassword
                                    ? 'Hide password'
                                    : 'Show password',
                                onPressed: () => setState(
                                    () => _showPassword = !_showPassword),
                              ),
                            ),
                            validator: (v) {
                              final password = v ?? '';
                              if (password.isEmpty) {
                                return 'Enter your password';
                              }
                              if (_signingUp && password.length < 8) {
                                return 'Use at least 8 characters';
                              }
                              return null;
                            },
                          ),
                          if (_error != null) ...[
                            const SizedBox(height: 12),
                            Semantics(
                              liveRegion: true,
                              child: Text(_error!,
                                  style: TextStyle(color: colors.error)),
                            ),
                          ],
                          const SizedBox(height: 20),
                          FilledButton(
                            onPressed: _busy ? null : _submit,
                            style: FilledButton.styleFrom(
                              minimumSize: const Size.fromHeight(52),
                            ),
                            child: _busy
                                ? const SizedBox.square(
                                    dimension: 20,
                                    child: CircularProgressIndicator(
                                        strokeWidth: 2),
                                  )
                                : Text(
                                    _signingUp ? 'Create account' : 'Log in'),
                          ),
                          const SizedBox(height: 8),
                          TextButton(
                            style: TextButton.styleFrom(
                                minimumSize: const Size.fromHeight(48)),
                            onPressed: _busy
                                ? null
                                : () => setState(() {
                                      _signingUp = !_signingUp;
                                      _error = null;
                                    }),
                            child: Text(
                              _signingUp
                                  ? 'Have an account? Log in'
                                  : 'New here? Create an account',
                            ),
                          ),
                          if (!_signingUp) ...[
                            const SizedBox(height: 8),
                            OutlinedButton(
                              onPressed:
                                  _busy || _bypassBusy ? null : _bypass,
                              style: OutlinedButton.styleFrom(
                                minimumSize: const Size.fromHeight(48),
                              ),
                              child: _bypassBusy
                                  ? const SizedBox.square(
                                      dimension: 20,
                                      child: CircularProgressIndicator(
                                          strokeWidth: 2),
                                    )
                                  : const Text('Bypass'),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
