import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../core/api_client.dart';
import 'router.dart';
import 'state.dart';
import 'theme.dart';

class DermaCareApp extends StatefulWidget {
  const DermaCareApp({super.key, this.api});

  /// Injectable for tests.
  final ApiClient? api;

  @override
  State<DermaCareApp> createState() => _DermaCareAppState();
}

class _DermaCareAppState extends State<DermaCareApp> {
  late final AppState _state = AppState(widget.api ?? ApiClient());
  late final GoRouter _router = buildRouter(_state);

  @override
  Widget build(BuildContext context) {
    return AppScope(
      state: _state,
      child: MaterialApp.router(
        title: 'DermaCare',
        theme: buildTheme(),
        themeMode: ThemeMode.light,
        builder: (context, child) => PastelBackground(child: child ?? const SizedBox()),
        routerConfig: _router,
        debugShowCheckedModeBanner: false,
        scrollBehavior: const _AppScrollBehavior(),
      ),
    );
  }
}

/// Lets lists scroll with touch, mouse drag, trackpad and scroll wheel (simulator and desktop testing).
class _AppScrollBehavior extends MaterialScrollBehavior {
  const _AppScrollBehavior();

  @override
  Set<PointerDeviceKind> get dragDevices => PointerDeviceKind.values.toSet();

  @override
  ScrollPhysics getScrollPhysics(BuildContext context) =>
      const BouncingScrollPhysics(parent: AlwaysScrollableScrollPhysics());
}
