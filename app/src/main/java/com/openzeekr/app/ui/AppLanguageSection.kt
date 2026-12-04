package com.openzeekr.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.openzeekr.app.R
import com.openzeekr.app.config.AppLanguage
import com.openzeekr.app.ui.theme.Brand

@Composable
fun AppLanguageSection(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val languages = listOf(AppLanguage.SYSTEM, AppLanguage.THAI, AppLanguage.ENGLISH)
    val current = AppLanguage.selected(context)
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(stringResource(R.string.language_title), color = Brand.text, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
        StudioSegmented(
            listOf(stringResource(R.string.language_system), "ไทย", "English"),
            languages.indexOf(current).coerceAtLeast(0),
        ) { index -> AppLanguage.apply(context, languages[index]) }
    }
}
