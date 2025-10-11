import { Component, useState } from 'react'
import { Button, HStack, VStack, Textarea} from '@chakra-ui/react'
import { FaChalkboardTeacher } from 'react-icons/fa';
import { SiGoogleforms } from 'react-icons/si';
import './App.css'

function App() {
  return (
      <>
        <div>
            <HStack>
              <Button colorPalette="teal" variant="solid"> 
                <FaChalkboardTeacher /> For Supervisor
              </Button>
              <Button colorPalette="teal" variant="outline">
                <SiGoogleforms /> For Student 
              </Button>
            </HStack>
            <Textarea variant="outline" placeholder="placeholder" />
        </div>
      </>
  )
}

export default App
