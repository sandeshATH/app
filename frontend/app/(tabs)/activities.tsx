import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Alert,
  RefreshControl,
  Modal,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  TextInput,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import api from '../../utils/api';

interface Activity {
  id: string;
  type: string;
  title: string;
  description: string;
  related_to: string;
  related_id: string;
  related_name: string;
  created_at: string;
}

const ACTIVITY_TYPES = ['Call', 'Meeting', 'Email', 'Note'];

export default function Activities() {
  const [activities, setActivities] = useState<Activity[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [formData, setFormData] = useState({
    type: 'Call',
    title: '',
    description: '',
    related_to: 'lead',
    related_id: '',
    related_name: '',
  });

  useEffect(() => {
    fetchActivities();
  }, []);

  const fetchActivities = async () => {
    try {
      const response = await api.get('/activities');
      setActivities(response.data);
    } catch (error) {
      Alert.alert('Error', 'Failed to fetch activities');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleSave = async () => {
    if (!formData.title || !formData.description || !formData.related_name) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    try {
      await api.post('/activities', formData);
      setModalVisible(false);
      resetForm();
      fetchActivities();
    } catch (error) {
      Alert.alert('Error', 'Failed to save activity');
    }
  };

  const resetForm = () => {
    setFormData({
      type: 'Call',
      title: '',
      description: '',
      related_to: 'lead',
      related_id: '',
      related_name: '',
    });
  };

  const getActivityIcon = (type: string) => {
    const icons: { [key: string]: any } = {
      Call: 'call',
      Meeting: 'calendar',
      Email: 'mail',
      Note: 'document-text',
    };
    return icons[type] || 'document-text';
  };

  const getActivityColor = (type: string) => {
    const colors: { [key: string]: string } = {
      Call: '#2196F3',
      Meeting: '#FF9800',
      Email: '#4CAF50',
      Note: '#9C27B0',
    };
    return colors[type] || '#999';
  };

  const renderActivity = ({ item }: { item: Activity }) => (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <View
          style={[
            styles.iconContainer,
            { backgroundColor: getActivityColor(item.type) + '20' },
          ]}
        >
          <Ionicons
            name={getActivityIcon(item.type)}
            size={24}
            color={getActivityColor(item.type)}
          />
        </View>
        <View style={styles.cardContent}>
          <View style={styles.titleRow}>
            <Text style={styles.cardTitle}>{item.title}</Text>
            <View
              style={[
                styles.typeBadge,
                { backgroundColor: getActivityColor(item.type) },
              ]}
            >
              <Text style={styles.typeText}>{item.type}</Text>
            </View>
          </View>
          <Text style={styles.cardDescription}>{item.description}</Text>
          <View style={styles.metaRow}>
            <Ionicons name="person-outline" size={14} color="#666" />
            <Text style={styles.metaText}>{item.related_name}</Text>
            <Text style={styles.metaDot}> • </Text>
            <Text style={styles.metaText}>
              {new Date(item.created_at).toLocaleDateString()}
            </Text>
          </View>
        </View>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={activities}
        renderItem={renderActivity}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.list}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={fetchActivities} />
        }
        ListEmptyComponent={
          <View style={styles.emptyState}>
            <Ionicons name="list-outline" size={64} color="#ccc" />
            <Text style={styles.emptyText}>No activities yet</Text>
            <Text style={styles.emptySubtext}>
              Tap + to log your first activity
            </Text>
          </View>
        }
      />

      <TouchableOpacity
        style={styles.fab}
        onPress={() => setModalVisible(true)}
      >
        <Ionicons name="add" size={28} color="#fff" />
      </TouchableOpacity>

      <Modal
        visible={modalVisible}
        animationType="slide"
        transparent={false}
        onRequestClose={() => {
          setModalVisible(false);
          resetForm();
        }}
      >
        <KeyboardAvoidingView
          behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
          style={styles.modalContainer}
        >
          <View style={styles.modalHeader}>
            <TouchableOpacity
              onPress={() => {
                setModalVisible(false);
                resetForm();
              }}
            >
              <Text style={styles.modalCancel}>Cancel</Text>
            </TouchableOpacity>
            <Text style={styles.modalTitle}>Log Activity</Text>
            <TouchableOpacity onPress={handleSave}>
              <Text style={styles.modalSave}>Save</Text>
            </TouchableOpacity>
          </View>

          <ScrollView style={styles.modalContent}>
            <Text style={styles.label}>Activity Type</Text>
            <View style={styles.typeOptions}>
              {ACTIVITY_TYPES.map((type) => (
                <TouchableOpacity
                  key={type}
                  style={[
                    styles.typeOption,
                    formData.type === type && styles.typeOptionActive,
                  ]}
                  onPress={() => setFormData({ ...formData, type })}
                >
                  <Ionicons
                    name={getActivityIcon(type)}
                    size={20}
                    color={
                      formData.type === type ? '#fff' : getActivityColor(type)
                    }
                  />
                  <Text
                    style={[
                      styles.typeOptionText,
                      formData.type === type && styles.typeOptionTextActive,
                    ]}
                  >
                    {type}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>

            <Text style={styles.label}>Title *</Text>
            <TextInput
              style={styles.input}
              value={formData.title}
              onChangeText={(text) => setFormData({ ...formData, title: text })}
              placeholder="e.g., Follow-up call"
            />

            <Text style={styles.label}>Description *</Text>
            <TextInput
              style={[styles.input, styles.textArea]}
              value={formData.description}
              onChangeText={(text) =>
                setFormData({ ...formData, description: text })
              }
              placeholder="What was discussed or done?"
              multiline
              numberOfLines={4}
            />

            <Text style={styles.label}>Related To</Text>
            <View style={styles.relatedOptions}>
              <TouchableOpacity
                style={[
                  styles.relatedOption,
                  formData.related_to === 'lead' && styles.relatedOptionActive,
                ]}
                onPress={() => setFormData({ ...formData, related_to: 'lead' })}
              >
                <Text
                  style={[
                    styles.relatedOptionText,
                    formData.related_to === 'lead' &&
                      styles.relatedOptionTextActive,
                  ]}
                >
                  Lead
                </Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[
                  styles.relatedOption,
                  formData.related_to === 'deal' && styles.relatedOptionActive,
                ]}
                onPress={() => setFormData({ ...formData, related_to: 'deal' })}
              >
                <Text
                  style={[
                    styles.relatedOptionText,
                    formData.related_to === 'deal' &&
                      styles.relatedOptionTextActive,
                  ]}
                >
                  Deal
                </Text>
              </TouchableOpacity>
            </View>

            <Text style={styles.label}>Lead/Deal Name *</Text>
            <TextInput
              style={styles.input}
              value={formData.related_name}
              onChangeText={(text) =>
                setFormData({ ...formData, related_name: text })
              }
              placeholder="John Doe or Deal Name"
            />

            <Text style={styles.helperText}>
              Enter the name of the lead or deal this activity is related to
            </Text>
          </ScrollView>
        </KeyboardAvoidingView>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  list: {
    padding: 16,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  cardHeader: {
    flexDirection: 'row',
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  cardContent: {
    flex: 1,
  },
  titleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#000',
    flex: 1,
  },
  typeBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  typeText: {
    color: '#fff',
    fontSize: 11,
    fontWeight: '600',
  },
  cardDescription: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
    lineHeight: 20,
  },
  metaRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  metaText: {
    fontSize: 12,
    color: '#999',
    marginLeft: 4,
  },
  metaDot: {
    fontSize: 12,
    color: '#999',
  },
  fab: {
    position: 'absolute',
    right: 16,
    bottom: 16,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#007AFF',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 4,
  },
  emptyState: {
    alignItems: 'center',
    padding: 48,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#999',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#ccc',
    marginTop: 8,
  },
  modalContainer: {
    flex: 1,
    backgroundColor: '#fff',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#000',
  },
  modalCancel: {
    fontSize: 16,
    color: '#666',
  },
  modalSave: {
    fontSize: 16,
    color: '#007AFF',
    fontWeight: '600',
  },
  modalContent: {
    flex: 1,
    padding: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#000',
    marginBottom: 8,
    marginTop: 16,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: '#f9f9f9',
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
  typeOptions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  typeOption: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: '#ddd',
    marginRight: 8,
    marginBottom: 8,
  },
  typeOptionActive: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  typeOptionText: {
    fontSize: 14,
    color: '#666',
    marginLeft: 6,
  },
  typeOptionTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
  relatedOptions: {
    flexDirection: 'row',
  },
  relatedOption: {
    flex: 1,
    paddingVertical: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ddd',
    alignItems: 'center',
    marginRight: 8,
  },
  relatedOptionActive: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  relatedOptionText: {
    fontSize: 16,
    color: '#666',
  },
  relatedOptionTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
  helperText: {
    fontSize: 12,
    color: '#999',
    marginTop: 4,
    fontStyle: 'italic',
  },
});
