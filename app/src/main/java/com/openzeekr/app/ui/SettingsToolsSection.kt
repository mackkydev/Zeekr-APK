package com.openzeekr.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.openzeekr.app.R

@Composable
internal fun SettingsToolsSection(onUpdates: (() -> Unit)?, onAndroidAuto: (() -> Unit)?) {
    if (onUpdates == null && onAndroidAuto == null) return
    CockpitCard {
        Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            onUpdates?.let { action ->
                GhostButton(stringResource(R.string.nav_tab_updates), Modifier.fillMaxWidth(), onClick = action)
            }
            onAndroidAuto?.let { action ->
                GhostButton(stringResource(R.string.nav_tab_android_auto), Modifier.fillMaxWidth(), onClick = action)
            }
        }
    }
}
