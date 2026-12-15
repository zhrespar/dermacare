import 'package:flutter/material.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/theme.dart';
import '../../core/config.dart';

class WelcomeScreen extends StatelessWidget {
  const WelcomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: Column(children: [
          Expanded(
            child: ListView(
              padding: const EdgeInsets.fromLTRB(24, 20, 24, 12),
              children: [
                Row(children: [
                  const _Logo(size: 44),
                  const SizedBox(width: 10),
                  Expanded(child: Text('DermaCare', style: text.titleLarge?.copyWith(letterSpacing: -0.3))),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                    decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.8), borderRadius: BorderRadius.circular(20)),
                    child: Text('Prototip', style: text.labelSmall?.copyWith(color: Palette.inkSoft)),
                  ),
                ]),
                const SizedBox(height: 28),
                const _Hero(),
                const SizedBox(height: 26),
                Text('Kişisel cilt bakımın,\nnedenleriyle birlikte.',
                    style: text.headlineMedium?.copyWith(fontWeight: FontWeight.w700, height: 1.2)),
                const SizedBox(height: 10),
                Text(
                  'Fotoğrafın, cilt profilin ve doğrulanmış ürün bilgisi birlikte değerlendirilir; '
                  'her öneri gerekçesiyle gösterilir.',
                  style: text.bodyLarge?.copyWith(color: Palette.inkSoft, height: 1.45),
                ),
                const SizedBox(height: 22),
                const Row(children: [
                  _Feature(
                      icon: Symbols.face_retouching_natural_rounded,
                      color: Palette.pink,
                      label: '3 yapay zekâ\nmodeli'),
                  SizedBox(width: 10),
                  _Feature(icon: Symbols.verified_rounded, color: Palette.matcha, label: '100 doğrulanmış\nürün'),
                  SizedBox(width: 10),
                  _Feature(icon: Symbols.routine_rounded, color: Palette.babyBlue, label: 'Sabah & akşam\nrutini'),
                ]),
                const SizedBox(height: 22),
                Container(
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: 0.7),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    const Icon(Symbols.shield_with_heart_rounded, size: 20, color: Palette.pinkDeep),
                    const SizedBox(width: 10),
                    Expanded(child: Text(disclaimer, style: text.bodySmall)),
                  ]),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 4),
            child: FilledButton(
              key: const Key('get-started'),
              onPressed: () => context.push(Routes.auth),
              child: const Text('Hesap oluştur'),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 0, 24, 12),
            child: TextButton(
              key: const Key('have-account'),
              onPressed: () => context.push('${Routes.auth}?mode=login'),
              child: const Text('Zaten hesabım var · Giriş yap'),
            ),
          ),
        ]),
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero();

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 190,
      child: Stack(alignment: Alignment.center, children: [
        Container(
          height: 190,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(32),
            gradient: const LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [Color(0xFFF7C6D7), Color(0xFFFDE4EC), Color(0xFFFFF1CC), Color(0xFFDDEBC8)],
            ),
          ),
        ),
        const Positioned(left: 22, top: 22, child: _Bubble(icon: Symbols.dermatology_rounded, color: Palette.pinkSoft)),
        const Positioned(right: 24, top: 30, child: _Bubble(icon: Symbols.airwave_rounded, color: Palette.babyBlue)),
        const Positioned(
            left: 40, bottom: 22, child: _Bubble(icon: Symbols.eye_tracking_rounded, color: Palette.butter)),
        const Positioned(
            right: 36, bottom: 20, child: _Bubble(icon: Symbols.water_drop_rounded, color: Palette.matcha)),
        Container(
          width: 112,
          height: 112,
          decoration: BoxDecoration(
            color: Colors.white,
            shape: BoxShape.circle,
            boxShadow: [
              BoxShadow(color: Palette.pinkDeep.withValues(alpha: 0.18), blurRadius: 30, offset: const Offset(0, 12))
            ],
          ),
          child: const Icon(Symbols.face_4_rounded, size: 62, color: Palette.pinkDeep),
        ),
      ]),
    );
  }
}

class _Bubble extends StatelessWidget {
  const _Bubble({required this.icon, required this.color});
  final IconData icon;
  final Color color;

  @override
  Widget build(BuildContext context) => Container(
        width: 48,
        height: 48,
        decoration: BoxDecoration(
          color: color,
          shape: BoxShape.circle,
          border: Border.all(color: Colors.white, width: 3),
        ),
        child: Icon(icon, size: 24, color: Palette.ink),
      );
}

class _Feature extends StatelessWidget {
  const _Feature({required this.icon, required this.color, required this.label});
  final IconData icon;
  final Color color;
  final String label;

  @override
  Widget build(BuildContext context) => Expanded(
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 6),
          decoration: BoxDecoration(
              color: Colors.white, borderRadius: BorderRadius.circular(18), border: Border.all(color: Palette.line)),
          child: Column(children: [
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(12)),
              child: Icon(icon, size: 22, color: Palette.ink),
            ),
            const SizedBox(height: 8),
            Text(label, textAlign: TextAlign.center, style: Theme.of(context).textTheme.labelMedium),
          ]),
        ),
      );
}

class _Logo extends StatelessWidget {
  const _Logo({this.size = 76});
  final double size;

  @override
  Widget build(BuildContext context) => Container(
        width: size,
        height: size,
        decoration: const BoxDecoration(
          shape: BoxShape.circle,
          gradient: LinearGradient(colors: [Palette.pink, Palette.butter]),
        ),
        child: Icon(Symbols.spa_rounded, color: Palette.pinkDeep, size: size * 0.55, fill: 1),
      );
}
