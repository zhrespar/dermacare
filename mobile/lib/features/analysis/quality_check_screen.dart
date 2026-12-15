import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import 'package:material_symbols_icons/symbols.dart';

import '../../app/theme.dart';
import '../../core/labels.dart' as l;
import '../../widgets/common.dart';

/// Uploads the photo, runs quality check + analysis, and gates the flow on the result.
class QualityCheckScreen extends StatefulWidget {
  const QualityCheckScreen({super.key});

  @override
  State<QualityCheckScreen> createState() => _QualityCheckScreenState();
}

class _QualityCheckScreenState extends State<QualityCheckScreen> {
  Object? _error;
  bool _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_started) return;
    _started = true;
    _run();
  }

  Future<void> _run() async {
    final app = AppScope.of(context);
    if (app.photo == null || app.analysis != null) return;
    setState(() => _error = null);
    try {
      app.analysis = await app.api.analyze(app.photo!, filename: app.photoName);
      app.update();
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final a = app.analysis;
    if (_error != null) {
      return PageScaffold(
        title: 'Kalite kontrolü',
        action: _run,
        actionLabel: 'Tekrar dene',
        children: [InfoCard(title: 'Analiz yapılamadı', body: errorText(_error!), tone: InfoTone.stop)],
      );
    }
    if (a == null) {
      return PageScaffold(title: 'Analiz', children: [
        if (app.photo != null) _Thumb(bytes: app.photo!),
        const SizedBox(height: 20),
        Text('Fotoğrafın inceleniyor', style: Theme.of(context).textTheme.titleLarge, textAlign: TextAlign.center),
        const SizedBox(height: 6),
        Text('Bu işlem birkaç saniye sürebilir.',
            style: Theme.of(context).textTheme.bodySmall, textAlign: TextAlign.center),
        const SizedBox(height: 16),
        ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: const LinearProgressIndicator(minHeight: 6, backgroundColor: Palette.pinkSoft),
        ),
        const SizedBox(height: 18),
        const _Step(icon: Symbols.center_focus_strong_rounded, color: Palette.babyBlue, text: 'Kalite kontrolü'),
        const _Step(icon: Symbols.dermatology_rounded, color: Palette.pink, text: 'Akne modeli'),
        const _Step(icon: Symbols.airwave_rounded, color: Palette.babyBlue, text: 'Kırışıklık modeli'),
        const _Step(icon: Symbols.eye_tracking_rounded, color: Palette.butter, text: 'Göz altı modeli'),
      ]);
    }
    final ok = a.qualityStatus == 'accepted';
    return PageScaffold(
      title: 'Kalite kontrolü',
      action: ok ? () => context.push(Routes.results) : () => context.pop(),
      actionLabel: ok ? 'Sonuçları gör' : 'Yeni fotoğraf çek',
      children: [
        if (app.photo != null) _Thumb(bytes: app.photo!),
        const SizedBox(height: 12),
        InfoCard(
          title: ok ? 'Fotoğraf uygun' : 'Fotoğraf analize uygun değil',
          body: ok
              ? 'Fotoğraf kontrolden geçti ve üç modelle analiz edildi.'
              : [
                  'Boşuna analiz yapmamak için fotoğrafı yeniden çekmen gerekiyor:',
                  ...a.qualityReasons.map((r) => '• ${l.label(l.qualityReasons, r)}'),
                ].join('\n'),
          tone: ok ? InfoTone.good : InfoTone.warn,
        ),
        if (ok) ...[
          const SectionTitle('Kontrol edilenler'),
          for (final c in const [
            'Tek bir yüz bulundu',
            'Netlik yeterli',
            'Işık yeterli ve eşit',
            'Yüz kameraya dönük',
            'Gözler ve göz altı görünüyor',
            'Saç veya gözlük yüzü kapatmıyor',
          ])
            _Step(icon: Symbols.check_circle_rounded, color: Palette.matcha, text: c, done: true),
        ],
      ],
    );
  }
}

class _Thumb extends StatelessWidget {
  const _Thumb({required this.bytes});
  final List<int> bytes;

  @override
  Widget build(BuildContext context) => Center(
        child: Container(
          padding: const EdgeInsets.all(4),
          decoration: const BoxDecoration(
            shape: BoxShape.circle,
            gradient: LinearGradient(colors: [Palette.pink, Palette.butter, Palette.babyBlue]),
          ),
          child: ClipOval(
            child: Image.memory(Uint8List.fromList(bytes), width: 150, height: 150, fit: BoxFit.cover),
          ),
        ),
      );
}

class _Step extends StatelessWidget {
  const _Step({required this.icon, required this.color, required this.text, this.done = false});
  final IconData icon;
  final Color color;
  final String text;
  final bool done;

  @override
  Widget build(BuildContext context) => Card(
        margin: const EdgeInsets.only(bottom: 8),
        child: ListTile(
          leading: Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(12)),
            child: Icon(icon, size: 20, color: done ? Palette.matchaDeep : Palette.ink, fill: done ? 1 : 0),
          ),
          title: Text(text),
          trailing:
              done ? null : const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2)),
        ),
      );
}
