import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:material_symbols_icons/symbols.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import '../../app/theme.dart';
import '../../core/config.dart';
import '../../core/labels.dart' as l;
import '../assistant/assistant_screen.dart';
import '../history/history_screen.dart';
import '../routine/routine_screen.dart';

/// Signed-in hub: dashboard + bottom navigation (home, routine, assistant, account).
class HomeShell extends StatelessWidget {
  const HomeShell({super.key});

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final tab = app.tab;
    final pages = <Widget>[
      const _Dashboard(),
      // Keyed by analysis so a new analysis rebuilds the routine tab.
      RoutineScreen(key: ValueKey('routine-${app.analysis?.id}')),
      const AssistantScreen(),
      const HistoryScreen(),
    ];
    return Scaffold(
      body: pages[tab],
      bottomNavigationBar: NavigationBar(
        key: const Key('home-nav'),
        selectedIndex: tab,
        backgroundColor: Colors.white.withValues(alpha: 0.92),
        indicatorColor: Palette.pink,
        surfaceTintColor: Colors.transparent,
        onDestinationSelected: (i) {
          app.tab = i;
          app.update();
        },
        destinations: const [
          NavigationDestination(
              icon: Icon(Symbols.home_rounded), selectedIcon: Icon(Symbols.home_rounded, fill: 1), label: 'Ana sayfa'),
          NavigationDestination(
              icon: Icon(Symbols.routine_rounded),
              selectedIcon: Icon(Symbols.routine_rounded, fill: 1),
              label: 'Rutinim'),
          NavigationDestination(
              icon: Icon(Symbols.chat_bubble_rounded),
              selectedIcon: Icon(Symbols.chat_bubble_rounded, fill: 1),
              label: 'Asistan'),
          NavigationDestination(
              icon: Icon(Symbols.person_rounded),
              selectedIcon: Icon(Symbols.person_rounded, fill: 1),
              label: 'Hesabım'),
        ],
      ),
    );
  }
}

void _startAnalysis(BuildContext context) {
  final app = AppScope.of(context);
  app.photo = null;
  app.analysis = null;
  app.recommendation = null;
  app.explanation = null;
  app.update();
  context.push(Routes.capture);
}

String _greetingName(String? email) {
  if (email == null || !email.contains('@')) return '';
  final n = email.split('@').first.split(RegExp(r'[._\-]')).first;
  return n.isEmpty ? '' : '${n[0].toUpperCase()}${n.substring(1)}';
}

class _Dashboard extends StatelessWidget {
  const _Dashboard();

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final text = Theme.of(context).textTheme;
    final name = _greetingName(app.email);
    final hour = DateTime.now().hour;
    final hello = hour < 12 ? 'Günaydın' : (hour < 18 ? 'İyi günler' : 'İyi akşamlar');
    return SafeArea(
      child: ListView(
        key: const Key('dashboard'),
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
        children: [
          Row(children: [
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(name.isEmpty ? hello : '$hello, $name', style: text.headlineSmall),
                const SizedBox(height: 2),
                Text('Cildin için bugün neler yapabiliriz?', style: text.bodyMedium?.copyWith(color: Palette.inkSoft)),
              ]),
            ),
            CircleAvatar(
              radius: 24,
              backgroundColor: Palette.pink,
              child: name.isEmpty
                  ? const Icon(Symbols.person_rounded, color: Palette.pinkDeep)
                  : Text(name[0], style: text.titleLarge?.copyWith(color: Palette.pinkDeep)),
            ),
          ]),
          const SizedBox(height: 20),
          const _HeroCard(),
          if (app.analysis != null) ...[
            const SizedBox(height: 16),
            const _LastAnalysisCard(),
          ],
          const SizedBox(height: 16),
          const _RoutineCard(),
          const SizedBox(height: 16),
          const _ProfileCard(),
          const SizedBox(height: 22),
          Text('Hızlı erişim', style: text.titleMedium),
          const SizedBox(height: 10),
          const _QuickActions(),
          const SizedBox(height: 22),
          const _TipCard(),
          const SizedBox(height: 16),
          Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Icon(Symbols.shield_with_heart_rounded, size: 18, color: Palette.pinkDeep),
            const SizedBox(width: 8),
            Expanded(child: Text(disclaimer, style: text.bodySmall)),
          ]),
        ],
      ),
    );
  }
}

class _HeroCard extends StatelessWidget {
  const _HeroCard();

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(28),
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFFF7C6D7), Color(0xFFFBE0E9), Color(0xFFFFF1CC)],
        ),
        boxShadow: [BoxShadow(color: Palette.pink.withValues(alpha: 0.8), blurRadius: 24, offset: const Offset(0, 10))],
      ),
      child: Row(children: [
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
              decoration:
                  BoxDecoration(color: Colors.white.withValues(alpha: 0.75), borderRadius: BorderRadius.circular(20)),
              child: Text('Yapay zekâ cilt analizi',
                  style: text.labelSmall?.copyWith(color: Palette.pinkDeep, fontWeight: FontWeight.w700)),
            ),
            const SizedBox(height: 10),
            Text('Cildini tek fotoğrafla tanı', style: text.titleLarge),
            const SizedBox(height: 6),
            Text('Akne, ince çizgi ve göz altı üç ayrı modelle incelenir.',
                style: text.bodySmall?.copyWith(color: Palette.ink)),
            const SizedBox(height: 14),
            FilledButton.icon(
              key: const Key('home-new-analysis'),
              onPressed: () => _startAnalysis(context),
              icon: const Icon(Symbols.photo_camera_front_rounded, size: 20),
              label: const Text('Analiz başlat'),
              style: FilledButton.styleFrom(minimumSize: const Size(0, 46)),
            ),
          ]),
        ),
        const SizedBox(width: 12),
        Container(
          width: 84,
          height: 84,
          decoration: BoxDecoration(color: Colors.white.withValues(alpha: 0.7), shape: BoxShape.circle),
          child: const Icon(Symbols.face_retouching_natural_rounded, size: 46, color: Palette.pinkDeep),
        ),
      ]),
    );
  }
}

class _Panel extends StatelessWidget {
  const _Panel({required this.icon, required this.color, required this.title, required this.child, this.trailing});
  final IconData icon;
  final Color color;
  final String title;
  final Widget child;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) => Card(
        margin: EdgeInsets.zero,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Container(
                width: 36,
                height: 36,
                decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(12)),
                child: Icon(icon, size: 20, color: Palette.ink),
              ),
              const SizedBox(width: 10),
              Expanded(child: Text(title, style: Theme.of(context).textTheme.titleMedium)),
              if (trailing != null) trailing!,
            ]),
            const SizedBox(height: 14),
            child,
          ]),
        ),
      );
}

class _Metric extends StatelessWidget {
  const _Metric({required this.icon, required this.color, required this.label, required this.value});
  final IconData icon;
  final Color color;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
        decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(16)),
        child: Column(children: [
          Icon(icon, size: 22, color: Palette.ink),
          const SizedBox(height: 6),
          Text(value, style: text.titleSmall, textAlign: TextAlign.center),
          Text(label, style: text.bodySmall, textAlign: TextAlign.center),
        ]),
      ),
    );
  }
}

class _LastAnalysisCard extends StatelessWidget {
  const _LastAnalysisCard();

  @override
  Widget build(BuildContext context) {
    final a = AppScope.of(context).analysis!;
    String pct(double? v) => v == null ? '—' : '%${(v * 100).round()}';
    return _Panel(
      icon: Symbols.analytics_rounded,
      color: Palette.babyBlue,
      title: 'Son analizin',
      trailing: TextButton(onPressed: () => context.push(Routes.results), child: const Text('Ayrıntı')),
      child: Row(children: [
        _Metric(
            icon: Symbols.dermatology_rounded,
            color: Palette.pinkSoft,
            label: 'Akne',
            value: l.label(l.severities, a.acne?.severity)),
        const SizedBox(width: 8),
        _Metric(
            icon: Symbols.airwave_rounded,
            color: Palette.babyBlue,
            label: 'İnce çizgi',
            value: pct(a.wrinkleAreaRatio)),
        const SizedBox(width: 8),
        _Metric(
            icon: Symbols.eye_tracking_rounded,
            color: Palette.butter,
            label: 'Göz altı',
            value: pct(a.underEyeProbability)),
      ]),
    );
  }
}

class _RoutineCard extends StatelessWidget {
  const _RoutineCard();

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final r = app.recommendation;
    final text = Theme.of(context).textTheme;
    void openRoutine() {
      app.tab = 1;
      app.update();
    }

    return _Panel(
      icon: Symbols.routine_rounded,
      color: Palette.matcha,
      title: 'Bakım rutinin',
      trailing: TextButton(onPressed: openRoutine, child: Text(r == null ? 'Oluştur' : 'Aç')),
      child: r == null
          ? Text(
              app.analysis == null
                  ? 'Analiz yaptığında rutinin bulgularına göre; yapmazsan yalnızca profiline göre hazırlanır.'
                  : 'Analizin hazır. Rutinini oluşturmak için dokun.',
              style: text.bodySmall)
          : Row(children: [
              _SlotTile(
                  icon: Symbols.clear_day_rounded,
                  color: Palette.butter,
                  title: 'Sabah',
                  steps: r.morningRoutine.length,
                  onTap: openRoutine),
              const SizedBox(width: 10),
              _SlotTile(
                  icon: Symbols.bedtime_rounded,
                  color: Palette.babyBlue,
                  title: 'Akşam',
                  steps: r.eveningRoutine.length,
                  onTap: openRoutine),
            ]),
    );
  }
}

class _SlotTile extends StatelessWidget {
  const _SlotTile(
      {required this.icon, required this.color, required this.title, required this.steps, required this.onTap});
  final IconData icon;
  final Color color;
  final String title;
  final int steps;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Expanded(
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(16),
          child: Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(16)),
            child: Row(children: [
              Icon(icon, color: Palette.ink, size: 24),
              const SizedBox(width: 10),
              Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(title, style: Theme.of(context).textTheme.titleSmall),
                Text('$steps adım', style: Theme.of(context).textTheme.bodySmall),
              ]),
            ]),
          ),
        ),
      );
}

class _ProfileCard extends StatelessWidget {
  const _ProfileCard();

  @override
  Widget build(BuildContext context) {
    final p = AppScope.of(context).profile;
    final answered = [
      p.skinType != null,
      p.sensitivity != null,
      p.allergies != null,
      p.goals.isNotEmpty,
      p.budgetMax != null
    ].where((x) => x).length;
    final chips = <String>[
      if (p.skinType != null) '${l.label(l.skinTypes, p.skinType)} cilt',
      if (p.sensitivity != null) l.label(l.sensitivities, p.sensitivity),
      for (final g in p.goals) l.label(l.needs, g),
    ];
    return _Panel(
      icon: Symbols.face_4_rounded,
      color: Palette.pink,
      title: 'Cilt profilin',
      trailing: TextButton(
        key: const Key('home-edit-profile'),
        onPressed: () => context.push(Routes.profile),
        child: const Text('Düzenle'),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        if (chips.isEmpty)
          Text('Profilin boş. Doldurursan öneriler sana göre kısıtlanır.', style: Theme.of(context).textTheme.bodySmall)
        else
          Wrap(spacing: 6, runSpacing: 6, children: [
            for (final c in chips)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                decoration: BoxDecoration(color: Palette.pinkSoft, borderRadius: BorderRadius.circular(20)),
                child: Text(c, style: Theme.of(context).textTheme.labelMedium),
              ),
          ]),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(
            child: ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: answered / 5,
                minHeight: 8,
                backgroundColor: Palette.pinkSoft,
                color: Palette.pinkDeep,
              ),
            ),
          ),
          const SizedBox(width: 10),
          Text('$answered/5 bilgi', style: Theme.of(context).textTheme.bodySmall),
        ]),
      ]),
    );
  }
}

class _QuickActions extends StatelessWidget {
  const _QuickActions();

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    void tab(int i) {
      app.tab = i;
      app.update();
    }

    final items = [
      (
        Symbols.shopping_bag_rounded,
        Palette.butter,
        'Ürün önerileri',
        () {
          if (app.recommendation == null) {
            tab(1);
          } else {
            context.push(Routes.products);
          }
        }
      ),
      (Symbols.chat_bubble_rounded, Palette.pink, 'Asistana sor', () => tab(2)),
      (Symbols.history_rounded, Palette.babyBlue, 'Geçmiş', () => tab(3)),
      (Symbols.photo_camera_front_rounded, Palette.matcha, 'Yeni analiz', () => _startAnalysis(context)),
    ];
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      mainAxisSpacing: 10,
      crossAxisSpacing: 10,
      childAspectRatio: 2.6,
      children: [
        for (final (icon, color, label, onTap) in items)
          Material(
            color: Colors.white,
            shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(18), side: const BorderSide(color: Palette.line)),
            child: InkWell(
              borderRadius: BorderRadius.circular(18),
              onTap: onTap,
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: Row(children: [
                  Container(
                    width: 36,
                    height: 36,
                    decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(12)),
                    child: Icon(icon, size: 20, color: Palette.ink),
                  ),
                  const SizedBox(width: 10),
                  Expanded(child: Text(label, style: Theme.of(context).textTheme.titleSmall)),
                ]),
              ),
            ),
          ),
      ],
    );
  }
}

class _TipCard extends StatelessWidget {
  const _TipCard();

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    const tips = [
      (Symbols.wb_sunny_rounded, 'Gün ışığında, pencereye dönük çek'),
      (Symbols.face_rounded, 'Makyajsız ve gözlüksüz ol'),
      (Symbols.center_focus_strong_rounded, 'Yüzünü kadraja ortala, karşıdan bak'),
    ];
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: Palette.butter.withValues(alpha: 0.7), borderRadius: BorderRadius.circular(20)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Icon(Symbols.lightbulb_rounded, color: Palette.butterDeep, fill: 1),
          const SizedBox(width: 8),
          Text('Daha doğru analiz için', style: text.titleSmall),
        ]),
        const SizedBox(height: 10),
        for (final (icon, t) in tips)
          Padding(
            padding: const EdgeInsets.only(bottom: 6),
            child: Row(children: [
              Icon(icon, size: 18, color: Palette.butterDeep),
              const SizedBox(width: 8),
              Expanded(child: Text(t, style: text.bodyMedium)),
            ]),
          ),
      ]),
    );
  }
}
