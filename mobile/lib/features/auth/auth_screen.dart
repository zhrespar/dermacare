import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import 'package:material_symbols_icons/symbols.dart';

import '../../app/theme.dart';
import '../../widgets/common.dart';

/// Privacy-notice version the user accepts at registration (stored server-side).
const consentVersion = '2026-11';

class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key, this.startWithLogin = false});
  final bool startWithLogin;

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> {
  final _email = TextEditingController();
  final _password = TextEditingController();
  late bool _register = !widget.startWithLogin;
  bool _consent = false;
  bool _busy = false;

  Future<void> _submit() async {
    final app = AppScope.of(context);
    setState(() => _busy = true);
    try {
      if (_register) {
        await app.api.register(_email.text.trim(), _password.text, consentVersion);
      } else {
        await app.api.login(_email.text.trim(), _password.text);
      }
      app.profile = await app.api.getProfile();
      app.email = _email.text.trim();
      app.onboarding = _register || app.profile.skinType == null;
      app.tab = 0;
      app.update();
      if (mounted) context.go(app.onboarding ? Routes.profile : Routes.home);
    } catch (e) {
      if (mounted) showError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final valid =
        _email.text.contains('@') && _password.text.length >= (_register ? 10 : 1) && (!_register || _consent);
    return PageScaffold(
      title: _register ? 'Hesap oluştur' : 'Giriş yap',
      action: valid ? _submit : null,
      actionLabel: _register ? 'Kayıt ol' : 'Giriş yap',
      busy: _busy,
      showDisabledAction: true,
      children: [
        Center(
          child: Container(
            width: 72,
            height: 72,
            decoration: const BoxDecoration(
              shape: BoxShape.circle,
              gradient: LinearGradient(colors: [Palette.pink, Palette.butter]),
            ),
            child: const Icon(Symbols.spa_rounded, color: Palette.pinkDeep, size: 38, fill: 1),
          ),
        ),
        const SizedBox(height: 14),
        Text(_register ? 'DermaCare\'a hoş geldin' : 'Tekrar hoş geldin',
            textAlign: TextAlign.center, style: Theme.of(context).textTheme.headlineSmall),
        const SizedBox(height: 6),
        Text(
          _register
              ? 'Hesabını oluştur; profilin ve analizlerin yalnızca sende kalsın.'
              : 'Kaldığın yerden devam etmek için giriş yap.',
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(color: Palette.inkSoft),
        ),
        const SizedBox(height: 22),
        SegmentedButton<bool>(
          segments: const [
            ButtonSegment(value: true, label: Text('Kayıt ol')),
            ButtonSegment(value: false, label: Text('Giriş yap')),
          ],
          selected: {_register},
          onSelectionChanged: (s) => setState(() => _register = s.first),
        ),
        const SizedBox(height: 16),
        TextField(
          key: const Key('email'),
          controller: _email,
          keyboardType: TextInputType.emailAddress,
          autofillHints: const [AutofillHints.email],
          decoration: const InputDecoration(labelText: 'E-posta', prefixIcon: Icon(Symbols.mail_rounded)),
          onChanged: (_) => setState(() {}),
        ),
        const SizedBox(height: 12),
        TextField(
          key: const Key('password'),
          controller: _password,
          obscureText: true,
          decoration: InputDecoration(
            labelText: 'Şifre',
            prefixIcon: const Icon(Symbols.lock_rounded),
            helperText: _register ? 'En az 10 karakter' : null,
          ),
          onChanged: (_) => setState(() {}),
        ),
        if (_register) ...[
          const SizedBox(height: 12),
          CheckboxListTile(
            key: const Key('consent'),
            contentPadding: EdgeInsets.zero,
            value: _consent,
            onChanged: (v) => setState(() => _consent = v ?? false),
            title: const Text(
              'Gizlilik bildirimini okudum. Fotoğrafımın yalnızca analiz için işlenmesini ve '
              'sonuçlarımın hesabımda saklanmasını kabul ediyorum. Hesabımı istediğim zaman silebilirim.',
            ),
          ),
        ],
        const Disclaimer(),
      ],
    );
  }
}
