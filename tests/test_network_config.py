from unittest.mock import Mock,patch
import pytest
from network_config import local_ipv4, private_ipv4
from red_local import base_url, already_running


@pytest.mark.parametrize('address', ['10.10.225.198','172.20.10.2','192.168.1.30'])
def test_private_lan_addresses(address):
    assert private_ipv4(address)
    assert base_url(address)==f'http://{address}:5000'


@pytest.mark.parametrize('address', ['127.0.0.1','0.0.0.0','8.8.8.8','169.254.1.1','malformada'])
def test_other_addresses_are_not_used_as_lan(address):
    assert not private_ipv4(address)


def test_detection_uses_active_private_route():
    route=Mock()
    route.getsockname.return_value=('10.10.225.198',51000)
    context=Mock()
    context.__enter__=Mock(return_value=route)
    context.__exit__=Mock(return_value=False)
    with patch('network_config.socket.socket',return_value=context),patch('network_config.socket.gethostbyname_ex',return_value=('pc',[],['127.0.0.1'])):
        assert local_ipv4()=='10.10.225.198'


def test_no_network_produces_actionable_error():
    with patch('network_config.socket.socket',side_effect=OSError),patch('network_config.socket.gethostbyname_ex',side_effect=OSError):
        with pytest.raises(ValueError,match='IPv4 privada'):
            local_ipv4()


def test_existing_foreign_listener_is_not_replaced():
    context=Mock()
    context.__enter__=Mock(return_value=Mock())
    context.__exit__=Mock(return_value=False)
    opener=Mock()
    opener.open.side_effect=OSError
    with patch('red_local.socket.create_connection',return_value=context),patch('red_local.urllib.request.build_opener',return_value=opener):
        with pytest.raises(ValueError,match='ocupado'):
            already_running('10.10.225.198')
