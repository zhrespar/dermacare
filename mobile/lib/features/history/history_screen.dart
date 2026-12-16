import 'package:flutter/material.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import '../../app/theme.dart';
import '../../core/labels.dart' as l;
import '../../core/models.dart';
import '../../widgets/common.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  Future<List<AnalysisSummary>>? _items;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _items ??= AppScope.of(context).api.history();
  }

  Future<void> _delete() async {
    final app = AppScope.of(context);
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Hesabımı sil'),
        content:
            const Text('Profiliniz, analizleriniz ve önerileriniz kalıcı olarak silinecek. Bu işlem geri alınamaz.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('Vazgeç')),
          FilledButton(
              key: const Key('confirm-delete'), onPressed: () => Navigator.pop(c, true), child: const Text('Sil')),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    try {
      await app.api.deleteAccount();
      app.signOut();
      if (mounted) context.go(Routes.welcome);
    } catch (e) {
      if (mounted) showError(context, e);
    }
  }

  Future<void> _open(String id) async {
    final app = AppScope.of(context);
    try {
      final a = await app.api.analysisById(id);
      app.photo = null; // photos are never stored
      app.analysis = a;
      app.recommendation = null;
      app.explanation = null;
      app.update();
      if (mounted) context.push(Routes.results);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(errorText(e))));
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    return PageScaffold(
      title: 'Hesabım',
      action: () {
        app.photo = null;
        app.analysis = null;
        app.recommendation = null;
        app.explanation = null;
        app.update();
        context.push(Routes.capture);
      },
      actionLabel: 'Yeni analiz',
      actionKey: const Key('new-analysis'),
      children: [
        Card(
          margin: const EdgeInsets.only(bottom: 4),
          child: ListTile(
            leading: const CircleAvatar(
                backgroundColor: Palette.pink, child: Icon(Symbols.person_rounded, color: Palette.pinkDeep)),
            title: Text(app.email ?? 'Hesabım'),
            subtitle: const Text('Verilerin yalnızca senin hesabında saklanır'),
          ),
        ),
        const SectionTitle('Analiz geçmişi'),
        FutureBuilder<List<AnalysisSummary>>(
          future: _items,
          builder: (context, snap) {
            if (snap.hasError) return Text(errorText(snap.error!));
            if (!snap.hasData) return const Center(child: CircularProgressIndicator());
            if (snap.data!.isEmpty) return const Text('Henüz kayıtlı analiz yok.');
            return Column(children: [
              for (final a in snap.data!)
                Card(
                  margin: const EdgeInsets.only(bottom: 10),
                  child: ListTile(
                    leading: Container(
                      width: 44,
                      height: 44,
                      decoration: BoxDecoration(color: Palette.pinkSoft, borderRadius: BorderRadius.circular(14)),
                      child: const Icon(Symbols.face_retouching_natural_rounded, color: Palette.pinkDeep),
                    ),
                    title: Text(
                      '${a.createdAt.toLocal().day.toString().padLeft(2, '0')}.'
                      '${a.createdAt.toLocal().month.toString().padLeft(2, '0')}.${a.createdAt.toLocal().year}',
                    ),
                    subtitle: Text(l.label(l.triageTitles, a.triageAction) + (a.isMock ? ' · deneme verisi' : '')),
                    trailing: const Icon(Symbols.chevron_right_rounded, color: Palette.inkSoft),
                    onTap: () => _open(a.id),
                  ),
                ),
            ]);
          },
        ),
        const SectionTitle('Hesap'),
        OutlinedButton.icon(
          onPressed: () => context.push(Routes.profile),
          icon: const Icon(Symbols.person_edit_rounded),
          label: const Text('Profilimi düzenle'),
        ),
        const SizedBox(height: 8),
        OutlinedButton.icon(
          key: const Key('sign-out'),
          onPressed: () {
            app.signOut();
            context.go(Routes.welcome);
          },
          icon: const Icon(Symbols.logout_rounded),
          label: const Text('Çıkış yap'),
        ),
        const SizedBox(height: 8),
        TextButton(
          key: const Key('delete-account'),
          onPressed: _delete,
          style: TextButton.styleFrom(foregroundColor: Theme.of(context).colorScheme.error),
          child: const Text('Hesabımı ve tüm verilerimi sil'),
        ),
        const SectionTitle('Hakkında'),
        const Disclaimer(),
      ],
    );
  }
}
