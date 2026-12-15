import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:go_router/go_router.dart';

import '../../app/theme.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import '../../core/labels.dart' as l;
import '../../core/models.dart';
import '../../widgets/common.dart';
import '../../widgets/mock_banner.dart';

class ResultsScreen extends StatelessWidget {
  const ResultsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final a = app.analysis;
    if (a == null) {
      return PageScaffold(
        title: 'Sonuçlar',
        action: () => context.go(Routes.capture),
        actionLabel: 'Fotoğraf çek',
        children: const [Text('Henüz analiz yok.')],
      );
    }
    final action = a.triage.action;
    final refer = action == 'refer_dermatologist';
    return PageScaffold(
      title: 'Sonuçlar',
      action: refer ? () => context.go(Routes.home) : () => context.push(Routes.routine),
      actionLabel:
          refer ? 'Ana sayfaya dön' : (action == 'proceed' ? 'Rutinimi oluştur' : 'Profile göre rutin oluştur'),
      children: [
        if (a.isMock) const MockBanner(),
        InfoCard(
          title: l.label(l.triageTitles, action),
          body: [
            l.label(l.triageTexts, action),
            for (final r in a.triage.reasons)
              if (l.triageReasons.containsKey(r)) '• ${l.triageReasons[r]}',
          ].join('\n'),
          tone: switch (action) {
            'proceed' => InfoTone.good,
            'refer_dermatologist' => InfoTone.stop,
            _ => InfoTone.warn,
          },
        ),
        if (!refer && app.photo != null) ...[
          const SizedBox(height: 8),
          Center(
            child: SizedBox(
              width: 220,
              child: _PhotoWithBoxes(bytes: app.photo!, boxes: a.acne?.lesions ?? const []),
            ),
          ),
          if ((a.acne?.lesions ?? const []).isNotEmpty) ...[
            const SizedBox(height: 4),
            Text('Kutular, tespit edilen akne lezyonlarını gösterir.', style: Theme.of(context).textTheme.bodySmall),
          ],
        ],
        if (!refer) ..._findings(context, a),
        const Disclaimer(),
      ],
    );
  }

  List<Widget> _findings(BuildContext context, AnalysisResult a) {
    String pct(double v) => '%${(v * 100).round()}';
    final small = Theme.of(context).textTheme.bodySmall;
    return [
      const SizedBox(height: 8),
      if (a.acne != null)
        _FindingCard(
          title: 'Akne',
          icon: Symbols.dermatology_rounded,
          color: Palette.pink,
          headline: l.label(l.severities, a.acne!.severity),
          children: [
            _Row('Model güveni', pct(a.acne!.severityProbabilities.reduce((x, y) => x > y ? x : y))),
            if (a.isMock || a.acne!.lesions.isNotEmpty) _Row('Lezyon sayısı', '${a.acne!.lesionCount}'),
            for (final r in a.regions) _Row('  ${l.label(l.regions, r.region)}', '${r.lesionCount} lezyon'),
            if (!a.isMock && a.acne!.lesions.isEmpty)
              Text('Tüm yüzün akne seviyesi değerlendirilir; lezyon konumu gösterilmez.', style: small),
          ],
        ),
      if (a.wrinkleAreaRatio != null)
        _FindingCard(
          title: 'Kırışıklık ve ince çizgiler',
          icon: Symbols.airwave_rounded,
          color: Palette.babyBlue,
          headline: '${pct(a.wrinkleAreaRatio!)} alan',
          progress: (a.wrinkleAreaRatio! * 5).clamp(0.0, 1.0),
          children: [
            if (a.wrinkleConfidence != null) _Row('Model güveni', pct(a.wrinkleConfidence!)),
          ],
        ),
      if (a.underEyePresent != null)
        _FindingCard(
          title: 'Göz altı torbası',
          icon: Symbols.eye_tracking_rounded,
          color: Palette.butter,
          headline: a.underEyePresent! ? 'Belirgin' : 'Belirgin değil',
          progress: a.underEyeProbability,
          children: [
            if (a.underEyeProbability != null) _Row('Olasılık', pct(a.underEyeProbability!)),
            Text('Yüz özelliği sınıflandırmasıdır; tıbbi değerlendirme değildir.', style: small),
          ],
        ),
      if (!a.isMock && a.modelVersions.isNotEmpty)
        Theme(
          data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
          child: ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: Text('Kullanılan modeller', style: Theme.of(context).textTheme.titleSmall),
            children: [
              for (final e in a.modelVersions.entries)
                Align(alignment: Alignment.centerLeft, child: Text('${e.key}: ${e.value}', style: small)),
              const SizedBox(height: 4),
              Text('Araştırma modelleri; telefon fotoğraflarında doğrulanmış performans iddia edilmez.', style: small),
            ],
          ),
        ),
    ];
  }
}

class _FindingCard extends StatelessWidget {
  const _FindingCard({
    required this.title,
    required this.icon,
    required this.color,
    required this.headline,
    this.progress,
    this.children = const [],
  });
  final String title, headline;
  final IconData icon;
  final Color color;
  final double? progress;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(14)),
              child: Icon(icon, color: Palette.ink, size: 26),
            ),
            const SizedBox(width: 12),
            Expanded(child: Text(title, style: t.titleSmall)),
            Text(headline, style: t.titleMedium?.copyWith(color: Palette.pinkDeep)),
          ]),
          if (progress != null) ...[
            const SizedBox(height: 12),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: progress,
                minHeight: 8,
                backgroundColor: color.withValues(alpha: 0.45),
                color: Palette.pinkDeep,
              ),
            ),
          ],
          if (children.isNotEmpty) const SizedBox(height: 8),
          ...children,
        ]),
      ),
    );
  }
}

class _Row extends StatelessWidget {
  const _Row(this.k, this.v);
  final String k, v;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 3),
        child: Row(children: [Expanded(child: Text(k)), Text(v, style: const TextStyle(fontWeight: FontWeight.w600))]),
      );
}

/// Draws normalized lesion boxes over the photo at its real aspect ratio.
class _PhotoWithBoxes extends StatelessWidget {
  const _PhotoWithBoxes({required this.bytes, required this.boxes});
  final Uint8List bytes;
  final List<LesionBox> boxes;

  Future<Size> _size() async {
    final codec = await ui.instantiateImageCodec(bytes);
    final f = await codec.getNextFrame();
    return Size(f.image.width.toDouble(), f.image.height.toDouble());
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<Size>(
      future: _size(),
      builder: (context, snap) {
        final ratio = snap.hasData ? snap.data!.width / snap.data!.height : 3 / 4;
        return ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: AspectRatio(
            aspectRatio: ratio,
            child: Stack(fit: StackFit.expand, children: [
              Image.memory(bytes, fit: BoxFit.fill),
              CustomPaint(painter: _BoxPainter(boxes, Theme.of(context).colorScheme.error)),
            ]),
          ),
        );
      },
    );
  }
}

class _BoxPainter extends CustomPainter {
  _BoxPainter(this.boxes, this.color);
  final List<LesionBox> boxes;
  final Color color;

  @override
  void paint(Canvas canvas, Size s) {
    final p = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;
    for (final b in boxes) {
      canvas.drawRect(Rect.fromLTRB(b.xMin * s.width, b.yMin * s.height, b.xMax * s.width, b.yMax * s.height), p);
    }
  }

  @override
  bool shouldRepaint(_BoxPainter old) => old.boxes != boxes;
}
