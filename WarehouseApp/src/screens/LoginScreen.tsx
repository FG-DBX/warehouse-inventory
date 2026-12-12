import React, {useState} from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {useLoginMutation} from '../api/warehouseApi';
import {apiErrorMessage} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {useAppDispatch} from '../store/store';
import {setCredentials} from '../store/authSlice';
import {Body, Btn, Card, Field, Hint, Screen} from '../components/ui';
import {colors, font, radius, space} from '../theme';

export default function LoginScreen() {
  const [loginMutation, {isLoading}] = useLoginMutation();
  const dispatch = useAppDispatch();
  const {reset} = useNav();
  const toast = useToast();
  const [login, setLogin] = useState('');
  const [password, setPassword] = useState('');

  const submit = async () => {
    const name = login.trim();
    if (!name || !password) {
      toast.show('Введите логин и пароль / 请输入账号和密码', 'error');
      return;
    }
    try {
      const data = await loginMutation({login: name, password}).unwrap();
      dispatch(setCredentials(data));
      reset(data.user.role === 'admin' ? 'adminHome' : 'clerkHome');
      toast.show(`Здравствуйте, ${data.user.name}! / 您好！`, 'success');
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  return (
    <Screen>
      <Body gap={space.md}>
        <View style={styles.hero}>
          <View style={styles.logo}>
            <Text style={styles.logoText}>ЛОГОТИП</Text>
            <Text style={styles.logoZh}>徽标</Text>
          </View>
          <Text style={styles.appTitle}>Управление запасами склада</Text>
          <Text style={styles.appTitleZh}>仓库库存管理系统</Text>
        </View>

        <Field
          labelRu="Логин"
          labelZh="登录名"
          placeholder="Введите логин / 请输入账号"
          value={login}
          onChangeText={setLogin}
          autoCapitalize="none"
          autoCorrect={false}
          returnKeyType="next"
        />
        <Field
          labelRu="Пароль"
          labelZh="密码"
          placeholder="Введите пароль / 请输入密码"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
          autoCapitalize="none"
          returnKeyType="go"
          onSubmitEditing={submit}
        />

        <Btn
          title={isLoading ? 'ВХОД…' : 'ВОЙТИ'}
          titleZh="登录"
          onPress={submit}
          disabled={isLoading}
        />

        <Text style={styles.forgot}>Забыли пароль? / 忘记密码？</Text>

        <Card style={styles.demo}>
          <Text style={styles.demoTitle}>Демо-доступы / 演示账号</Text>
          <View style={styles.demoRow}>
            <Text style={styles.demoKey}>ckadmin / 123456</Text>
            <Text style={styles.demoVal}>кладовщик / 仓库管理员</Text>
          </View>
          <View style={styles.demoRow}>
            <Text style={styles.demoKey}>admin / 123456</Text>
            <Text style={styles.demoVal}>администратор / 管理员</Text>
          </View>
          <View style={styles.demoRow}>
            <Text style={styles.demoKey}>sdadmin / 123456</Text>
            <Text style={styles.demoVal}>заблокирован / 已锁定</Text>
          </View>
          <Hint ru="Данные хранятся на сервере Django" zh="数据保存在 Django 服务器" />
        </Card>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  hero: {alignItems: 'center', gap: 6, paddingTop: space.xl, paddingBottom: space.md},
  logo: {
    width: 132,
    height: 92,
    borderRadius: radius.card,
    borderWidth: 1,
    borderColor: colors.primary,
    backgroundColor: colors.primarySoft,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 2,
    marginBottom: space.md,
  },
  logoText: {color: colors.text, fontSize: font.title, fontWeight: '700', letterSpacing: 1},
  logoZh: {color: colors.textFaint, fontSize: font.tiny},
  appTitle: {color: colors.text, fontSize: font.h2, fontWeight: '600'},
  appTitleZh: {color: colors.textFaint, fontSize: font.tiny},
  forgot: {
    color: colors.textFaint,
    fontSize: font.tiny,
    textAlign: 'center',
    marginTop: space.xs,
  },
  demo: {marginTop: space.lg, gap: 6},
  demoTitle: {color: colors.textDim, fontSize: font.small, marginBottom: 2},
  demoRow: {flexDirection: 'row', justifyContent: 'space-between', gap: space.md},
  demoKey: {color: colors.text, fontSize: font.small, fontFamily: 'monospace'},
  demoVal: {color: colors.textFaint, fontSize: font.tiny},
});
