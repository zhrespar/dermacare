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
              padding: const EdgeInsets.fromLTRB(24, 28, 24, 12),
              children: [
                const _Logo(),
                const SizedBox(height: 28),
                Text('DermaCare', style: text.displaySmall?.copyWith(letterSpacing: -0.5)),
                const SizedBox(height: 10),
                Text(
                  'Cildini tanı, sana uygun bakım rutinini nedenleriyle keşfet.',
                  style: text.titleMedium?.copyWith(color: Palette.inkSoft, fontWeight: FontWeight.w500, height: 1.4),
                ),
                const SizedBox(height: 28),
                const _Step(
                  n: '1',
                  color: Palette.pink,
                  icon: Symbols.face_4_rounded,
                  title: 'Cilt profilin',
                  body: 'Cilt tipin, hassasiyetin, alerjilerin ve hedeflerin.',
                ),
                const _Step(
                  n: '2',
                  color: Palette.babyBlue,
                  icon: Symbols.photo_camera_front_rounded,
                  title: 'Tek bir yüz fotoğrafı',
                  body: 'Akne, ince çizgi ve göz altı yapay zekâ ile incelenir.',
                ),
                const _Step(
                  n: '3',
                  color: Palette.matcha,
                  icon: Symbols.routine_rounded,
                  title: 'Sabah & akşam rutinin',
                  body: 'Doğrulanmış ürünlerden, her seçimin gerekçesiyle.',
                ),
                const SizedBox(height: 18),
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
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 16),
            child: FilledButton(
              key: const Key('get-started'),
              onPressed: () => context.push(Routes.auth),
              child: const Text('Başlayalım'),
            ),
          ),
        ]),
      ),
    );
  }
}

class _Logo extends StatelessWidget {
  const _Logo();

  @override
  Widget build(BuildContext context) => Align(
        alignment: Alignment.centerLeft,
        child: Container(
          width: 76,
          height: 76,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            gradient: const LinearGradient(colors: [Palette.pink, Palette.butter]),
            boxShadow: [
              BoxShadow(color: Palette.pink.withValues(alpha: 0.9), blurRadius: 24, offset: const Offset(0, 8))
            ],
          ),
          child: const Icon(Symbols.spa_rounded, color: Palette.pinkDeep, size: 40, fill: 1),
        ),
      );
}

class _Step extends StatelessWidget {
  const _Step({required this.n, required this.color, required this.icon, required this.title, required this.body});
  final String n;
  final Color color;
  final IconData icon;
  final String title;
  final String body;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(children: [
          Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(14)),
            child: Icon(icon, color: Palette.ink, size: 26),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('$n · $title', style: text.titleSmall),
              const SizedBox(height: 2),
              Text(body, style: text.bodySmall),
            ]),
          ),
        ]),
      ),
    );
  }
}
