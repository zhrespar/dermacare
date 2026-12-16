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
        action: () => context.push(Routes.capture),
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
        if (action != 'proceed')
          InfoCard(
            title: l.label(l.triageTitles, action),
            body: [
              l.label(l.triageTexts, action),
              for (final r in a.triage.reasons)
                if (l.triageReasons.containsKey(r)) '• ${l.triageReasons[r]}',
            ].join('\n'),
            tone: refer ? InfoTone.stop : InfoTone.warn,
          ),
        if (!refer && app.photo != null) ...[
          const SizedBox(height: 8),
          Center(
            child: SizedBox(
              width: 230,
              child: _PhotoWithBoxes(bytes: app.photo!, regions: a.regionDetails),
            ),
          ),
        ],
        if (!refer) ..._findings(context, a),
      ],
    );
  }

  List<Widget> _findings(BuildContext context, AnalysisResult a) {
    final small = Theme.of(context).textTheme.bodySmall;
    FindingScore? sc(String k) => a.scores[k];
    String pct(double v) => '%${(v * 100).round()}';
    final face = a.regionDetails.where((r) => !r.region.startsWith('under_eye')).toList();
    final acneTop = [...face.where((r) => r.acneFocus != null)]..sort((x, y) => y.acneFocus!.compareTo(x.acneFocus!));
    final wrTop = [...a.regionDetails.where((r) => (r.wrinkleRatio ?? 0) > 0)]
      ..sort((x, y) => y.wrinkleRatio!.compareTo(x.wrinkleRatio!));
    final ue = a.regionDetails.where((r) => r.region.startsWith('under_eye')).toList();
    return [
      const SizedBox(height: 12),
      Text(
          'Skorlar 0–100 arasıdır ve üç bulgu için aynı ölçeği kullanır: '
          '0–24 Düşük · 25–49 Orta · 50–74 Yüksek · 75–100 Çok yüksek.',
          style: small),
      const SizedBox(height: 10),
      if (a.acne != null)
        _FindingCard(
          title: 'Akne',
          icon: Symbols.dermatology_rounded,
          color: Palette.pink,
          score: sc('acne'),
          fallback: l.label(l.severities, a.acne!.severity),
          children: [
            if (acneTop.isNotEmpty) ...[
              Text('En yoğun bölgeler', style: Theme.of(context).textTheme.labelLarge),
              for (final r in acneTop.take(3)) _Bar(l.label(l.regions, r.region), r.acneFocus!),
            ],
          ],
        ),
      if (a.wrinkleAreaRatio != null)
        _FindingCard(
          title: 'Kırışıklık ve ince çizgiler',
          icon: Symbols.airwave_rounded,
          color: Palette.babyBlue,
          score: sc('wrinkles'),
          fallback: pct(a.wrinkleAreaRatio!),
          children: [
            if (wrTop.isNotEmpty) ...[
              Text('Çizgilerin görüldüğü bölgeler', style: Theme.of(context).textTheme.labelLarge),
              for (final r in wrTop.take(3))
                _Bar(l.label(l.regions, r.region), (r.wrinkleRatio! / 0.15).clamp(0.0, 1.0),
                    trailing: '${pct(r.wrinkleRatio!)} alan'),
            ],
          ],
        ),
      if (a.underEyePresent != null)
        _FindingCard(
          title: 'Göz altı torbası',
          icon: Symbols.eye_tracking_rounded,
          color: Palette.butter,
          score: sc('under_eye'),
          fallback: a.underEyePresent! ? 'Var' : 'Yok',
          children: [
            if (ue.isNotEmpty)
              Text('Değerlendirilen bölge: ${ue.map((r) => l.label(l.regions, r.region)).join(' ve ')}', style: small),
          ],
        ),
      if (a.regionDetails.isNotEmpty) ...[
        const SectionTitle('Bölgesel özet'),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(children: [
              const _RegionRow('Bölge', 'Akne', 'Çizgi', header: true),
              for (final r in a.regionDetails)
                _RegionRow(
                  l.label(l.regions, r.region),
                  r.acneFocus == null ? '—' : pct(r.acneFocus!),
                  r.wrinkleRatio == null ? '—' : pct(r.wrinkleRatio!),
                ),
              const SizedBox(height: 6),
              Text('Akne: akne modelinin dikkatinin bölgelere dağılımı. Çizgi: bölgedeki cildin çizgi kaplı oranı.',
                  style: small),
            ]),
          ),
        ),
      ],
    ];
  }
}

class _Bar extends StatelessWidget {
  const _Bar(this.label, this.value, {this.trailing});
  final String label;
  final double value;
  final String? trailing;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Row(children: [
          SizedBox(width: 92, child: Text(label)),
          Expanded(
            child: ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: LinearProgressIndicator(
                  value: value.clamp(0.0, 1.0),
                  minHeight: 7,
                  backgroundColor: Palette.pinkSoft,
                  color: Palette.pinkDeep),
            ),
          ),
          const SizedBox(width: 8),
          SizedBox(
              width: 64,
              child: Text(trailing ?? '%${(value * 100).round()}',
                  textAlign: TextAlign.end, style: const TextStyle(fontWeight: FontWeight.w600))),
        ]),
      );
}

class _RegionRow extends StatelessWidget {
  const _RegionRow(this.a, this.b, this.c, {this.header = false});
  final String a, b, c;
  final bool header;

  @override
  Widget build(BuildContext context) {
    final st = header ? Theme.of(context).textTheme.labelLarge : null;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(children: [
        Expanded(flex: 3, child: Text(a, style: st)),
        Expanded(flex: 2, child: Text(b, style: st, textAlign: TextAlign.end)),
        Expanded(flex: 2, child: Text(c, style: st, textAlign: TextAlign.end)),
      ]),
    );
  }
}

class _FindingCard extends StatelessWidget {
  const _FindingCard({
    required this.title,
    required this.icon,
    required this.color,
    required this.score,
    required this.fallback,
    this.children = const [],
  });
  final String title, fallback;
  final FindingScore? score;
  final IconData icon;
  final Color color;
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
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(title, style: t.titleSmall),
                Text(score == null ? fallback : l.label(l.levels, score!.level),
                    style: t.bodyMedium?.copyWith(color: Palette.pinkDeep, fontWeight: FontWeight.w600)),
              ]),
            ),
            if (score != null)
              Text.rich(TextSpan(children: [
                TextSpan(text: '${score!.score}', style: t.headlineSmall?.copyWith(fontWeight: FontWeight.w700)),
                TextSpan(text: ' /100', style: t.bodySmall),
              ])),
          ]),
          if (score != null) ...[
            const SizedBox(height: 12),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: score!.score / 100,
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

/// Draws normalized lesion boxes over the photo at its real aspect ratio.
class _PhotoWithBoxes extends StatelessWidget {
  const _PhotoWithBoxes({required this.bytes, required this.regions});
  final Uint8List bytes;
  final List<RegionDetail> regions;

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
              CustomPaint(painter: _RegionPainter(regions)),
            ]),
          ),
        );
      },
    );
  }
}

/// Outlines each facial region; fill strength follows its acne focus / wrinkle coverage.
class _RegionPainter extends CustomPainter {
  _RegionPainter(this.regions);
  final List<RegionDetail> regions;

  @override
  void paint(Canvas canvas, Size s) {
    for (final r in regions) {
      final v = ((r.acneFocus ?? 0) * 1.6 + (r.wrinkleRatio ?? 0) * 4).clamp(0.0, 1.0);
      final rect = Rect.fromLTRB(r.box[0] * s.width, r.box[1] * s.height, r.box[2] * s.width, r.box[3] * s.height);
      final rr = RRect.fromRectAndRadius(rect, const Radius.circular(8));
      canvas.drawRRect(rr, Paint()..color = Palette.pinkDeep.withValues(alpha: 0.08 + 0.32 * v));
      canvas.drawRRect(
          rr,
          Paint()
            ..color = Colors.white.withValues(alpha: 0.85)
            ..style = PaintingStyle.stroke
            ..strokeWidth = 1.5);
    }
  }

  @override
  bool shouldRepaint(_RegionPainter old) => old.regions != regions;
}
