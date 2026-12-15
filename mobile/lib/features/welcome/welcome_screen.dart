import 'package:flutter/material.dart';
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
                  color: Palette.mint,
                  icon: Icons.face_retouching_natural,
                  title: 'Cilt profilin',
                  body: 'Cilt tipin, hassasiyetin, alerjilerin ve hedeflerin.',
                ),
                const _Step(
                  n: '2',
                  color: Palette.lavender,
                  icon: Icons.photo_camera_outlined,
                  title: 'Tek bir yüz fotoğrafı',
                  body: 'Akne, ince çizgi ve göz altı yapay zekâ ile incelenir.',
                ),
                const _Step(
                  n: '3',
                  color: Palette.peach,
                  icon: Icons.wb_twilight,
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
                    const Icon(Icons.shield_outlined, size: 18, color: Palette.sageDeep),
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
            gradient: const LinearGradient(colors: [Palette.blush, Palette.lavender, Palette.mint]),
            boxShadow: [
              BoxShadow(color: Palette.lavender.withValues(alpha: 0.8), blurRadius: 24, offset: const Offset(0, 8))
            ],
          ),
          child: const Icon(Icons.spa_outlined, color: Palette.sageDeep, size: 38),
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
            child: Icon(icon, color: Palette.ink),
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
